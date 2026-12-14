<p align="center">
  <img src="./assets/agent-skills-hero.png" alt="Abstract layers and connected nodes representing reusable AI agent skills" width="100%">
</p>

<h1 align="center">Agent Skills</h1>

<p align="center">
  Portable, source-grounded workflows for AI coding agents.
</p>

<p align="center">
  <a href="https://skills.sh/fr13dman/skills"><img src="https://skills.sh/b/fr13dman/skills" alt="skills.sh installs"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-8b5cf6.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/format-Agent%20Skills-22d3ee.svg" alt="Agent Skills format">
</p>

This repository contains reusable skills for AI coding tools that support the open Agent Skills format, including Codex, Claude Code, Cursor, and other agents supported by the [`skills`](https://github.com/vercel-labs/skills) CLI.

## Install

Browse the available skills and choose an agent interactively:

```bash
npx skills@latest add fr13dman/skills
```

Install one skill directly:

```bash
npx skills@latest add fr13dman/skills --skill code-atlas
```

Install it for a specific agent:

```bash
# Codex
npx skills@latest add fr13dman/skills --skill code-atlas -a codex

# Claude Code
npx skills@latest add fr13dman/skills --skill code-atlas -a claude-code

# Cursor
npx skills@latest add fr13dman/skills --skill code-atlas -a cursor
```

Add `-g` for a global installation available across projects. Add `-y` to skip confirmation prompts:

```bash
npx skills@latest add fr13dman/skills --skill code-atlas -a codex -g -y
```

## Available skills

| Skill | What it does | Install |
| --- | --- | --- |
| [`code-atlas`](./skills/code-atlas/) | Maps an unfamiliar codebase through verified architecture, design patterns, diagrams, entity glossaries, real use-case traces, and security and performance analysis. | `npx skills@latest add fr13dman/skills --skill code-atlas` |
| [`ios-adversarial-qa`](./skills/ios-adversarial-qa/) | Dogfoods and pressure-tests an iOS or iPad app, asks before installing missing prerequisites, and delivers an interactive HTML report. | `npx skills@latest add fr13dman/skills --skill ios-adversarial-qa` |

### Code Atlas

`code-atlas` creates an evidence-based guide to a local project, source archive, checkout, or repository URL. It:

- Builds a source-linked architecture and component map
- Explains design patterns using their actual implementations and callers
- Delivers a standalone HTML walkthrough with an embedded architecture diagram and offers editable diagram source when supported
- Defines the important classes, interfaces, entities, events, and data models
- Guides readers through at least three real use cases with interactive steps that connect the request, exact source excerpts, intermediate values, and final response
- Reviews authentication, authorization, security controls, performance mechanisms, and algorithms
- Ends with up to three focused comprehension questions

The workflow is read-only by default. It does not install dependencies, run untrusted repository scripts, start services, or modify the codebase being explained.

Example request:

```text
Walk me through this repository's architecture and trace three important use cases.
```

Agents that support explicit invocation may expose it as `$code-atlas` in Codex or `/code-atlas` in Claude Code.

### iOS Adversarial QA

`ios-adversarial-qa` drives an installed iOS or iPad app on a simulator, records runtime findings, and writes an interactive HTML report for review. It:

- Checks Node.js, `agent-device`, Xcode, Python 3, and the companion skills `accessibility-engineering` and `mobile-ios-design`
- Asks for confirmation before installing any missing library, skill, or optional MCP server
- Walks first launch, navigation, sheets, and primary controls, then pressures Dynamic Type, appearance, persistence, and iPad layout
- Delivers `dogfood-output/report.html` with severity filters, search, evidence viewing, phases, coverage, and recommended actions

Example request:

```text
Dogfood this iOS app and pressure-test the main flows. Show me the HTML report when you are done.
```

Agents that support explicit invocation may expose it as `$ios-adversarial-qa` in Codex or `/ios-adversarial-qa` in Claude Code.

## Manage installed skills

```bash
# List installed skills
npx skills@latest list

# Check for updates
npx skills@latest check

# Update this skill
npx skills@latest update code-atlas

# Remove this skill
npx skills@latest remove code-atlas
```

## Repository structure

```text
.
├── assets/
│   └── agent-skills-hero.png
├── skills/
│   ├── code-atlas/
│   │   ├── SKILL.md
│   │   ├── agents/
│   │   │   └── openai.yaml
│   │   └── references/
│   │       ├── source-links.md
│   │       └── visuals.md
│   └── ios-adversarial-qa/
│       ├── SKILL.md
│       ├── agents/
│       │   └── openai.yaml
│       ├── references/
│       │   ├── commands.md
│       │   ├── prerequisites.md
│       │   └── report-html.md
│       └── scripts/
│           ├── build-report.py
│           ├── check-prereqs.py
│           └── install-prereqs.py
├── LICENSE
└── README.md
```

Every installable skill has a `SKILL.md` with portable instructions and may include supporting references, scripts, or assets. `agents/openai.yaml` provides optional OpenAI interface metadata; other compatible agents can use the core skill without it.

## License

Released under the [MIT License](./LICENSE).
