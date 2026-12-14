#!/usr/bin/env python3
"""Report iOS adversarial QA prerequisites. Does not install anything."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


SKILL_NAMES = ("accessibility-engineering", "mobile-ios-design")


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True)


def node_status() -> dict:
    binary = shutil.which("node")
    if not binary:
        return {"name": "node", "required": True, "present": False, "detail": "node was not found"}
    result = run([binary, "--version"])
    version = result.stdout.strip().lstrip("v")
    parts = []
    for piece in version.split("."):
        try:
            parts.append(int(piece))
        except ValueError:
            parts.append(0)
    while len(parts) < 3:
        parts.append(0)
    supported = tuple(parts[:3]) >= (22, 12, 0)
    return {
        "name": "node",
        "required": True,
        "present": supported,
        "detail": f"node {version}" + ("" if supported else " is older than 22.12"),
    }


def agent_device_status() -> dict:
    binary = shutil.which("agent-device")
    if not binary:
        return {
            "name": "agent-device",
            "required": True,
            "present": False,
            "detail": "agent-device was not found",
        }
    result = run([binary, "--version"])
    version = (result.stdout or result.stderr).strip() or "unknown"
    return {
        "name": "agent-device",
        "required": True,
        "present": result.returncode == 0,
        "detail": f"{binary} ({version})",
    }


def xcode_status() -> dict:
    xcodebuild = shutil.which("xcodebuild")
    simctl = run(["xcrun", "--find", "simctl"]) if shutil.which("xcrun") else None
    present = bool(xcodebuild) and simctl is not None and simctl.returncode == 0
    detail = "xcodebuild and simctl are available" if present else "Xcode simctl was not found"
    return {"name": "xcode", "required": True, "present": present, "detail": detail}


def python_status() -> dict:
    binary = shutil.which("python3")
    return {
        "name": "python3",
        "required": True,
        "present": bool(binary),
        "detail": binary or "python3 was not found",
    }


def skill_dirs() -> list[Path]:
    home = Path.home()
    cwd = Path.cwd()
    return [
        cwd / ".cursor" / "skills",
        cwd / ".agents" / "skills",
        cwd / ".claude" / "skills",
        cwd / ".codex" / "skills",
        home / ".cursor" / "skills",
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".codex" / "skills",
    ]


def skill_status(name: str) -> dict:
    matches = [str(directory / name / "SKILL.md") for directory in skill_dirs() if (directory / name / "SKILL.md").is_file()]
    return {
        "name": name,
        "required": False,
        "present": bool(matches),
        "detail": matches[0] if matches else f"{name} was not found",
    }


def mcp_status() -> dict:
    candidates = [
        Path.cwd() / ".cursor" / "mcp.json",
        Path.cwd() / ".mcp.json",
        Path.home() / ".cursor" / "mcp.json",
    ]
    found = []
    for path in candidates:
        if not path.is_file():
            continue
        try:
            data = json.loads(path.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        servers = data.get("mcpServers", {})
        if isinstance(servers, dict) and "agent-device" in servers:
            found.append(str(path))
    return {
        "name": "agent-device-mcp",
        "required": False,
        "present": bool(found),
        "detail": found[0] if found else "agent-device MCP server is not configured",
    }


def main() -> int:
    checks = [
        node_status(),
        agent_device_status(),
        xcode_status(),
        python_status(),
        *[skill_status(name) for name in SKILL_NAMES],
        mcp_status(),
    ]
    missing_required = [item["name"] for item in checks if item["required"] and not item["present"]]
    missing_optional = [item["name"] for item in checks if not item["required"] and not item["present"]]
    payload = {
        "checks": checks,
        "missingRequired": missing_required,
        "missingOptional": missing_optional,
        "ready": not missing_required,
    }
    json.dump(payload, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0 if payload["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
