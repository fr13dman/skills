# Prerequisites

Check these before the first simulator command. The check script only reports. It does not install.

## Required to run the pass

| Item | Why | Install when missing, and only after the user confirms |
| --- | --- | --- |
| Node.js 22.12 or newer | `agent-device` requires it | Do not install or upgrade Node. Ask the user to install a supported version. |
| `agent-device` | Drives the simulator, captures snapshots, audits, screenshots, and logs | `npm install -g agent-device` |
| Xcode with `simctl` | Builds the app and hosts the iOS Simulator | Do not install Xcode. Ask the user to install Xcode and select it with `xcode-select`. |
| Python 3 | Builds the interactive HTML report | Do not install Python. Ask the user to install Python 3. |

If `agent-device` is already installed, keep that version. Do not upgrade it during the prerequisite step.

## Companion skills

Install a companion skill only when it is not already present in the project or the user's skill directories.

| Skill | Why this pass uses it | Install |
| --- | --- | --- |
| `accessibility-engineering` | Interprets contrast, accessible names, control state, and target size against WCAG. Use that interpretation for the findings. Do not run its browser audit scripts against the iOS app. | `npx skills@latest add addyosmani/agent-skills --skill accessibility-engineering -g -y` |
| `mobile-ios-design` | Supplies the iOS expectations used while judging the running app: 44 point targets, Dynamic Type, navigation, sheets, and iPad layout. | `npx skills@latest add wshobson/agents --skill mobile-ios-design -g -y` |

Add `-a cursor`, `-a claude-code`, or `-a codex` when the current agent is known. The `-y` flag skips the installer's own prompt because the user already confirmed with the agent.

## Optional MCP server

The CLI is the reproducible path. Offer the MCP server only as an optional addition.

For Cursor, merge this entry into the existing MCP config. Do not remove other servers:

```json
"agent-device": {
  "command": "agent-device",
  "args": ["mcp"]
}
```

After adding it, tell the user to reload MCP.

## Confirmation

Show the user every missing item, the exact command, and the path or package it will change. Ask for confirmation before installing anything.

- If the user confirms, run the approved installs, then check again.
- If the user declines a companion skill, continue the pass and record that the skill was not installed.
- If the user declines a required tool, or a required tool is still missing after the check, stop before building or launching the app.
- If the user declines the optional MCP server, continue with the CLI.
