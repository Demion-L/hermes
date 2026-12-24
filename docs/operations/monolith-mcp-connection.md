# HERMES — MONOLITH MCP connection (development tooling)

Lets a planning assistant (Kurama, ChatGPT) observe HERMES engineering state and manage TODO proposals.
It is development/governance tooling only: **HERMES does not depend on it at runtime.**
References: MONOLITH `docs/guides/mcp-setup.md`, `docs/reference/shared-agent-transport.md` (EXPERIMENTAL).
MONOLITH documents hosted-assistant (ChatGPT) use as a demonstration, not a supported integration.

## Layout

| | HERMES | SphynX | MONOLITH Core | MONOLITH Enterprise |
|---|---|---|---|---|
| MCP service | `hermes-mcp` :8789 | `sphynx-mcp` :8788 | `monolith-core-mcp` :8787 | `radar-gateway` :8790 |
| Tunnel service | `hermes-tunnel` :8793 | `sphynx-tunnel` :8792 | `monolith-core-tunnel` :8791 | `radar-tunnel` :8080 |
| Secrets (0600, outside Git) | `~/.config/hermes-transport/` | `~/.config/sphynx-transport/` | `~/.config/monolith-core-transport/` | `~/.config/radar-gateway/` |
| Instance id | `861baf89a069` | `45853851dd63` | `5d282561eb38` | — |

`hermes-mcp` runs the globally installed `monolith` CLI (0.2.0) against this checkout. Its unit can write only to
`.monolith/durable/` (git-ignored) and `.monolith/memory/long-term/ideas/`. `ExecStart` holds the absolute CLI path under
`~/.nvm`: after switching the Node version or upgrading the CLI, check `~/.config/systemd/user/hermes-mcp.service` and
restart it. Both services are user units wanted by `default.target`; lingering is enabled for the user.

## Local server setup (already done on this machine)

1. `monolith transport init` in the repository root.
2. Create the token and header file (mode 0600):

   ```
   umask 077; mkdir -p ~/.config/hermes-transport; cd ~/.config/hermes-transport
   openssl rand -hex 24 | tr -d '\n' > token
   printf 'Bearer %s' "$(cat token)" > mcp-auth-header
   ```

3. Create `~/.config/systemd/user/hermes-mcp.service`: copy the SphynX unit layout with port 8789, the HERMES token file,
   this checkout as `WorkingDirectory`, `--project` and `ReadWritePaths`.
4. `systemctl --user daemon-reload && systemctl --user enable --now hermes-mcp.service`

## Owner steps (once)

1. Use the existing HERMES tunnel; do not create a second one. Its id is infrastructure configuration and is not kept in Git:
   take it from the OpenAI platform, or on a configured machine from `~/.config/hermes-tunnel/hermes.yaml`.
   It has the form `tunnel_` + 32 hex characters (`<tunnel_id>` below).
2. Have a runtime API key with **Tunnels Read + Use**
   (<https://platform.openai.com/settings/organization/api-keys>). A separate key for HERMES is recommended.
3. In a terminal on this machine, from the repository root (the key is typed with hidden input; do not paste it into a chat):

   ```
   bash scripts/ops/hermes-mcp-tunnel-setup.sh <tunnel_id>
   ```

4. In ChatGPT: <https://chatgpt.com/#settings/Connectors> → enable developer mode if asked → create a connector named
   `HERMES MONOLITH`, connection type **Tunnel**, the HERMES tunnel, authentication **None** (the tunnel client adds the
   bearer header locally). Do not edit the existing connectors. ChatGPT's labels may differ from these.
5. In a chat with the new connector ask for `instance_info`: it must return `861baf89a069`
   (`monolith transport info` here). The server name is the same as Core's, so only the instance id tells them apart.

## Scope

Project Observer, TODO management, engineering context, and recommendations/prompts prepared by Kurama.
Agent Transport is **not** used by this integration: do not publish tasks.

## Limits and risks

- The server cannot switch Agent Transport off. `publish_task`, `submit_review_feedback` and `accept_report` stay
  available to the connector; `--read-only` removes only the three TODO tools.
- Owner approval of a task is a local CLI command and is procedural only. Agents must never run `transport approve`.
- Anyone holding the bearer token, or with access to the connector, can call every tool.
- `create_todo` writes a proposal file into `.monolith/memory/long-term/ideas/`, which Git tracks; it appears in
  `git status` until the owner commits or removes it. A TODO is a proposal, not an instruction.
- `list_todos` shows TODO proposals only; plain ideas such as `IDEA-001` are not listed.
- The server reads this checkout: the branch and working tree it reports are those of this directory.
- The legacy per-worktree state files were moved to `.git/monolith/legacy/` on 2026-12-24 (copies in
  `../_backups/`). Never run `monolith state adopt` on them: it replaces the shared state with an older, smaller set of
  Missions (see `docs/hermes/gov-001/03-RECOVERY-PLAN.md` §3).

## Verify

```
monolith evidence run -- python3 -I scripts/ops/hermes-mcp-verify.py
```

Read-only; covers the local server, authentication and isolation from the other two local MCP ports. It does not cover the
tunnel or ChatGPT: on 2026-12-24 (~13:27 UTC) Kurama reported through the connector that `instance_info`,
`get_project_status`, `get_git_state` and `list_todos` passed (a reported result, not reproducible from this repository).
TODO writes were first exercised locally on 2026-12-24 (IDEA-002…005, not through the tunnel); Agent Transport has
not been exercised. The systemd units live in `~/.config/systemd/user/`, outside Git.

## Operate

```
systemctl --user status hermes-mcp hermes-tunnel
journalctl --user -u hermes-mcp -u hermes-tunnel -n 50
systemctl --user disable --now hermes-tunnel hermes-mcp    # disconnect HERMES only
rm ~/.config/hermes-transport/openai-runtime-key           # then rerun the setup script to replace the key
```
