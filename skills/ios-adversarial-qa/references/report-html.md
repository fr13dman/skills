# Interactive HTML report

The review artifact is `./dogfood-output/report.html`. Write `./dogfood-output/report.json` first, then build the page:

```bash
python3 <skill-dir>/scripts/build-report.py ./dogfood-output/report.json ./dogfood-output/report.html
```

`<skill-dir>` is the directory that contains this skill's `SKILL.md`.

Keep `report.md` as the same content in Markdown. The HTML page is what the user opens to review the pass.

## `report.json`

```json
{
  "meta": {
    "title": "App dogfood and pressure-test report",
    "date": "YYYY-MM-DD",
    "bundleId": "com.example.app",
    "branch": "main",
    "commit": "abc1234",
    "toolVersion": "0.21.48",
    "scope": "Cold start, tabs, sheets, Dynamic Type, appearance, and iPad layout",
    "devices": [
      {
        "role": "primary",
        "name": "iPhone simulator",
        "os": "18.6",
        "udid": "00000000-0000-0000-0000-000000000000",
        "session": "app-qa"
      }
    ]
  },
  "phases": [
    {
      "id": "phase-0",
      "name": "Build, install, and launch",
      "status": "PASS",
      "tested": "Fresh install opens the first-run screen.",
      "findingIds": [],
      "evidence": ["screenshots/launch.png"]
    }
  ],
  "findings": [
    {
      "id": "F-01",
      "severity": "medium",
      "category": "accessibility",
      "title": "Primary action is shorter than 44 points",
      "screen": "First-run gate",
      "expected": "The control is at least 44 by 44 points.",
      "actual": "The control measures 120 by 18 points.",
      "repro": "agent-device --session app-qa audit",
      "evidence": ["screenshots/launch.png"],
      "notes": ""
    }
  ],
  "actions": [
    {
      "id": "A-01",
      "priority": "P1",
      "severity": "medium",
      "title": "Enlarge the first-run primary action",
      "findingIds": ["F-01"],
      "observed": "The primary action is shorter than 44 points.",
      "instructions": "Give the control a minimum height of 44 points and keep its label.",
      "verification": "Re-run the audit on the first-run screen and recapture screenshots/launch.png."
    }
  ],
  "coverage": [
    {
      "surface": "First-run gate",
      "status": "visited",
      "notes": ""
    }
  ],
  "residualRisks": [
    "Physical-device haptics and audio were not tested."
  ]
}
```

Severity is `critical`, `high`, `medium`, or `low`.

Phase status is `PASS`, `PASS WITH FINDINGS`, `FAIL`, or `NOT RUN`.

Coverage status is `visited`, `partial`, or `not reached`.

Evidence paths are relative to `dogfood-output/`. A path may also start with `dogfood-output/`. The builder fails when a referenced evidence file is missing.

Escape report text in the page. Do not paste raw HTML from the app, logs, or findings into the page.

## Page behavior

The page opens from disk. It uses embedded CSS and JavaScript, with no CDN.

It includes:

- Summary counts by severity
- Search across findings
- Filters for severity, category, and phase
- Finding cards with expected result, actual result, repro commands, and evidence
- Evidence thumbnails that open a larger view, with previous and next controls
- Recommended actions linked to finding ids
- Phase results and the coverage list
- Residual risks

With JavaScript disabled, every finding, action, phase, and evidence image stays visible.

After the page is written, confirm the file exists and is non-empty. Open it when a browser is available and check that filters change the visible findings, that an evidence image opens, and that the unfiltered page still shows every finding.
