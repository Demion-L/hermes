#!/usr/bin/env python3
"""Fill the campaign template with Evidence ids and write the final manifest OUTSIDE tracked files.

Evidence is valid only at the HEAD it was recorded on, so the manifest with real EVD ids is never committed.
Default output: <git-common-dir>/monolith/campaign/manifest.json. Read-only for the repository itself.

    python3 -I render_manifest.py --integrity EVD-NNNN --governance EVD-MMMM [--out FILE] [--reuse OLD_MANIFEST]

--reuse keeps the Story texts of an earlier rendered manifest and replaces only the cited Evidence ids. Use it after a
PARTIAL apply: already finalized capsules must keep exactly the same text.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def git(*args):
    return subprocess.run(["git", *args], cwd=HERE, check=True, capture_output=True, text=True).stdout.strip()


def evidence(root, evd_id):
    path = root / ".monolith" / "memory" / "long-term" / "verification" / f"{evd_id}.json"
    if not path.is_file():
        sys.exit(f"{evd_id}: no record at {path}")
    record = json.loads(path.read_text(encoding="utf-8"))
    if (record["provenance"], record["result"], record["dirty"]) != ("OBSERVED", "pass", False):
        sys.exit(f"{evd_id}: must be OBSERVED, pass, recorded on a clean tree")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--integrity", required=True)
    parser.add_argument("--governance", required=True)
    parser.add_argument("--out")
    parser.add_argument("--reuse")
    args = parser.parse_args()

    root = Path(git("rev-parse", "--show-toplevel"))
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    out = Path(args.out).resolve() if args.out else common / "monolith" / "campaign" / "manifest.json"
    if out.is_relative_to(root) and not out.is_relative_to(root / ".git"):
        sys.exit("refusing to write the final manifest inside the working tree")

    integrity, governance = evidence(root, args.integrity), evidence(root, args.governance)
    if integrity["gitHead"] != governance["gitHead"]:
        sys.exit("the two Evidence records were taken at different revisions")
    ids = {"integrity": [args.integrity], "governance": [args.governance]}

    if args.reuse:
        manifest = json.loads(Path(args.reuse).read_text(encoding="utf-8"))
    else:
        values = {
            "__HEAD__": integrity["gitHead"],
            "__EVD_INTEGRITY__": args.integrity,
            "__EVD_GOVERNANCE__": args.governance,
            "__CMD_INTEGRITY__": integrity["command"],
            "__CMD_GOVERNANCE__": governance["command"],
        }

        def fill(node):
            if isinstance(node, str):
                for key, value in values.items():
                    node = node.replace(key, value)
                return node
            if isinstance(node, list):
                return [fill(x) for x in node]
            if isinstance(node, dict):
                return {k: fill(v) for k, v in node.items()}
            return node

        manifest = json.loads((HERE / "manifest.template.json").read_text(encoding="utf-8"))
        for story in manifest["stories"]:
            proposal = json.loads((HERE / story.pop("proposalFile")).read_text(encoding="utf-8"))
            story["proposal"] = fill(proposal)

    for group in manifest["evidence"]:
        group["ids"] = ids[group["kind"]]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
