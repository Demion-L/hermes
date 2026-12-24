#!/usr/bin/env bash
# Owner step: connect the HERMES MCP server (127.0.0.1:8789) to ChatGPT through its own OpenAI Secure MCP Tunnel.
# Development tooling only; HERMES runtime does not use it. See docs/operations/monolith-mcp-connection.md.
#
#   hermes-mcp-tunnel-setup.sh <tunnel_id>
#
# The runtime API key is asked for with hidden input and stored in a 0600 file outside Git.
# A saved key is reused; delete the file to enter a new one. HERMES_DRY_RUN=1 writes the profile and unit only.
set -euo pipefail
umask 077

tunnel_id=${1:-}
[[ $# -eq 1 && $tunnel_id =~ ^tunnel_[0-9a-f]{32}$ ]] || { echo "usage: $0 <tunnel_id: tunnel_ + 32 hex>" >&2; exit 1; }
for other in "$HOME"/.config/monolith-core-tunnel/*.yaml "$HOME"/.config/sphynx-tunnel/*.yaml \
  "$HOME"/.config/radar-gateway/tunnel-profile.yaml; do
  if [[ -f $other ]] && grep -q "$tunnel_id" "$other"; then
    echo "refused: this tunnel_id already serves another project ($other)" >&2; exit 1
  fi
done

secrets=$HOME/.config/hermes-transport
conf=$HOME/.config/hermes-tunnel
unit=$HOME/.config/systemd/user/hermes-tunnel.service
client=$HOME/.local/opt/radar-acceptance/tunnel-client
key_file=$secrets/openai-runtime-key
[[ -s $secrets/mcp-auth-header ]] || { echo "missing $secrets/mcp-auth-header (set up hermes-mcp first)" >&2; exit 1; }
[[ -x $client ]] || { echo "tunnel client not found: $client" >&2; exit 1; }
mkdir -p "$conf" "$(dirname "$unit")"

if [[ ${HERMES_DRY_RUN:-} != 1 && ! -s $key_file ]]; then
  read -rsp 'OpenAI runtime API key (hidden): ' key; echo
  [[ -n $key ]] || { echo 'empty key' >&2; exit 1; }
  printf '%s' "$key" > "$key_file"
  unset key
fi

cat > "$conf/hermes.yaml" <<YAML
config_version: 1
control_plane:
  base_url: "https://api.openai.com"
  tunnel_id: "$tunnel_id"
  api_key: "file:$key_file"
health:
  listen_addr: "127.0.0.1:8793"
admin_ui:
  open_browser: false
log:
  level: info
  format: json
mcp:
  oauth_discovery: disabled
  extra_headers:
    Authorization: "file:$secrets/mcp-auth-header"
  server_urls:
    - channel: main
      url: "http://127.0.0.1:8789/mcp"
YAML

cat > "$unit" <<UNIT
[Unit]
Description=HERMES OpenAI Secure MCP Tunnel client (health 127.0.0.1:8793)
Wants=hermes-mcp.service
After=hermes-mcp.service network-online.target
StartLimitIntervalSec=0

[Service]
Type=simple
WorkingDirectory=$conf
ExecStartPre=/usr/bin/timeout 60 /bin/bash -c 'until (exec 3<>/dev/tcp/127.0.0.1/8789) 2>/dev/null; do sleep 1; done'
ExecStart=$client run --profile hermes --profile-dir $conf
Restart=always
RestartSec=5
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=read-only
UMask=0077

[Install]
WantedBy=default.target
UNIT

if [[ ${HERMES_DRY_RUN:-} == 1 ]]; then
  systemctl --user daemon-reload
  echo "dry run: wrote $conf/hermes.yaml and $unit (not enabled, not started)"; exit 0
fi

systemctl --user daemon-reload
systemctl --user enable hermes-tunnel.service
systemctl --user restart hermes-tunnel.service
for _ in $(seq 30); do
  if curl -fsS -o /dev/null http://127.0.0.1:8793/readyz 2>/dev/null; then
    echo 'hermes-tunnel is ready. Now add the connector in ChatGPT.'; exit 0
  fi
  sleep 2
done
echo 'tunnel is not ready; check: journalctl --user -u hermes-tunnel -n 50' >&2
echo "if the key was wrong: rm $key_file and run this script again" >&2
exit 1
