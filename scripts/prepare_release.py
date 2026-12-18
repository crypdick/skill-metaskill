"""Prepare the skill-metaskill plugin manifests for a GitHub Actions release."""

import argparse
import json
import os
import re
import subprocess
from pathlib import Path

NAME = "skill-metaskill"
CLAUDE = Path(".claude-plugin/plugin.json")
CODEX = Path(".codex-plugin/plugin.json")
MARKETPLACE = Path(".claude-plugin/marketplace.json")


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True)


def release_state(source: str, version: str) -> str:
    head, parents, message = git("log", "-1", "--format=%H%n%P%n%B").split("\n", 2)
    if head == source:
        return "new"
    if parents == source and message.rstrip() == f"Release {version}\n\nSource-Commit: {source}":
        return "retry"
    return "stale"


def version_parts(value: str) -> tuple[int, int, int]:
    parts = value.split(".") if isinstance(value, str) else []
    if len(parts) != 3 or not all(re.fullmatch("0|[1-9][0-9]*", part) for part in parts):
        raise ValueError(f"Expected a major.minor.patch version, got {value!r}")
    major, minor, patch = map(int, parts)
    return major, minor, patch


def prepare(source: str, previous: str) -> tuple[str, str]:
    manifests = {}
    for path in (CLAUDE, CODEX, MARKETPLACE):
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(manifest, dict) or manifest.get("name") != NAME:
            raise ValueError(f"{path} must be named {NAME}")
        manifests[path] = manifest

    plugins = manifests[MARKETPLACE]["plugins"]
    if not isinstance(plugins, list) or len(plugins) != 1 or plugins[0]["name"] != NAME:
        raise ValueError(f"{MARKETPLACE} must register only {NAME}")

    version = manifests[CLAUDE]["version"]
    current = version_parts(version)
    state = release_state(source, version)
    if state != "new":
        return state, version

    # A branch creation has no prior commit. Publish the declared version.
    if previous != "0" * 40:
        baseline = json.loads(git("show", f"{previous}:{CLAUDE}"))["version"]
        prior = version_parts(baseline)
        if current < prior:
            raise ValueError(f"Plugin version decreased from {baseline} to {version}")
        if current == prior:
            major, minor, patch = current
            version = f"{major}.{minor}.{patch + 1}"

    for path, manifest in manifests.items():
        entry = plugins[0] if path == MARKETPLACE else manifest
        if entry.get("version") != version:
            entry["version"] = version
            path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return state, version


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="Commit that triggered the workflow")
    parser.add_argument("--previous", required=True, help="Branch tip before the push")
    args = parser.parse_args()
    for name, value in vars(args).items():
        if not re.fullmatch("[0-9a-f]{40}", value):
            parser.error(f"--{name} must be a full Git commit SHA")
    try:
        output = Path(os.environ["GITHUB_OUTPUT"])
        state, version = prepare(args.source, args.previous)
        with output.open("a", encoding="utf-8") as stream:
            stream.write(f"state={state}\nversion={version}\n")
    except (KeyError, OSError, subprocess.CalledProcessError, TypeError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
