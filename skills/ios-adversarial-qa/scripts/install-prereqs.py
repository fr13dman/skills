#!/usr/bin/env python3
"""Install confirmed iOS adversarial QA prerequisites."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


SKILL_INSTALLS = {
    "accessibility-engineering": [
        "npx",
        "skills@latest",
        "add",
        "addyosmani/agent-skills",
        "--skill",
        "accessibility-engineering",
        "-g",
        "-y",
    ],
    "mobile-ios-design": [
        "npx",
        "skills@latest",
        "add",
        "wshobson/agents",
        "--skill",
        "mobile-ios-design",
        "-g",
        "-y",
    ],
}


def run(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True)


def install_agent_device() -> None:
    npm = shutil.which("npm")
    if not npm:
        raise SystemExit("npm was not found; cannot install agent-device")
    run([npm, "install", "-g", "agent-device"])


def install_skill(name: str, agent: str | None) -> None:
    command = list(SKILL_INSTALLS[name])
    if agent:
        command.extend(["-a", agent])
    run(command)


def mcp_config_path() -> Path:
    project = Path.cwd() / ".cursor" / "mcp.json"
    if project.is_file():
        return project
    return Path.home() / ".cursor" / "mcp.json"


def install_mcp() -> None:
    path = mcp_config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        data = json.loads(path.read_text())
    else:
        data = {}
    servers = data.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        raise SystemExit(f"{path} has an unexpected mcpServers value")
    if "agent-device" in servers:
        print(f"agent-device MCP server is already configured in {path}")
        return
    servers["agent-device"] = {"command": "agent-device", "args": ["mcp"]}
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(f"added agent-device MCP server to {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirmed", action="store_true", help="Required. Pass only after the user confirms.")
    parser.add_argument(
        "--only",
        required=True,
        help="Comma-separated items: agent-device, accessibility-engineering, mobile-ios-design, mcp",
    )
    parser.add_argument("--agent", help="Optional skills CLI agent name, such as cursor")
    args = parser.parse_args()
    if not args.confirmed:
        raise SystemExit("Refusing to install until --confirmed is passed after the user agrees.")

    requested = [item.strip() for item in args.only.split(",") if item.strip()]
    allowed = {"agent-device", "accessibility-engineering", "mobile-ios-design", "mcp"}
    unknown = [item for item in requested if item not in allowed]
    if unknown:
        raise SystemExit("Unknown install items: " + ", ".join(unknown))

    for item in requested:
        if item == "agent-device":
            install_agent_device()
        elif item == "mcp":
            install_mcp()
        else:
            install_skill(item, args.agent)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
