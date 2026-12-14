# iOS adversarial QA commands

Read this when running the pass. Prefer `agent-device help <command>` when a flag may have changed.

## Session commands

Keep one named session per device. Example names: `app-qa` for the phone, `app-ipad` for the tablet.

```bash
agent-device --session app-qa --platform ios --udid <UDID> logs clear --restart
agent-device --session app-qa --platform ios --udid <UDID> audit
agent-device --session app-qa --platform ios --udid <UDID> snapshot -i
agent-device --session app-qa --platform ios --udid <UDID> screenshot ./dogfood-output/screenshots/<screen>.png --overlay-refs
agent-device --session app-qa --platform ios --udid <UDID> press 'label="Continue"' --settle
agent-device --session app-qa --platform ios --udid <UDID> scroll down 0.8 --settle
agent-device --session app-qa --platform ios --udid <UDID> back --settle
agent-device --session app-qa --platform ios --udid <UDID> gesture swipe left-edge --settle
agent-device --session app-qa --platform ios --udid <UDID> wait text "Today" 5000
agent-device --session app-qa --platform ios --udid <UDID> find text "Filled" exists
agent-device --session app-qa --platform ios --udid <UDID> logs path
agent-device --session app-qa --platform ios --udid <UDID> logs mark "rapid tap"
```

Wait timeouts are integer milliseconds in the trailing argument. Do not write `5s`.

`--settle` belongs on press, click, fill, longpress, scroll, and back. Do not pass it to open, snapshot, or close.

For a race or animation:

```bash
agent-device --session app-qa record start ./dogfood-output/videos/<issue>.mp4
agent-device --session app-qa record stop
```

Inspect logs after rapid taps and sheet handoffs for presentation errors.

## Dynamic Type and appearance

```bash
agent-device --session app-qa --platform ios --udid <UDID> settings text-size
agent-device --session app-qa --platform ios --udid <UDID> settings text-size accessibility-extra-extra-extra-large
agent-device --session app-qa --platform ios --udid <UDID> open <bundle-id> --relaunch
agent-device --session app-qa --platform ios --udid <UDID> screenshot ./dogfood-output/a11y/xxxl-<screen>.png --overlay-refs
agent-device --session app-qa --platform ios --udid <UDID> settings text-size <recorded-size>

agent-device --session app-qa --platform ios --udid <UDID> settings appearance dark
agent-device --session app-qa --platform ios --udid <UDID> screenshot ./dogfood-output/a11y/dark-<screen>.png
agent-device --session app-qa --platform ios --udid <UDID> settings appearance light
```

The app adopts a new text size only after relaunch. If settings refuses on a physical device, record large text and appearance as not done.

## iPad session

Boot, install, and open the iPad with its own session and UDID. Do not reuse the phone session. Save captures as `./dogfood-output/screenshots/ipad-<screen>.png`.

## Markdown companion

Write `./dogfood-output/report.md` with the same findings as `report.json`.

```markdown
# <App> dogfood and pressure-test report

- **Date:** <date>
- **Target app:** <bundle-id> (branch <branch>, HEAD <commit>)
- **Tooling:** agent-device <version>
- **Devices:**
  - Primary: <model>, iOS <version>, UDID <udid>, session <name>
  - Secondary: <model>, iOS <version>, UDID <udid>, session <name>
- **Scope:** <surfaces visited>

## Severity summary

| Severity | Count | Highlights |
| --- | ---: | --- |
| Critical | 0 | |
| High | 0 | |
| Medium | 0 | |
| Low | 0 | |

## Phase results

### <phase>
- **Status:** PASS | PASS WITH FINDINGS | FAIL
- **Tested:** <actions>
- **Findings:** <ids>
- **Evidence:** <paths>

## Findings

### F-01 (<severity> · <category>)
- **Screen:** <screen>
- **Expected:** <expected>
- **Actual:** <actual, including measured size when relevant>
- **Repro:** `<commands>`
- **Evidence:** `<paths>`

## Recommended actions

### Action 1 (<priority> · <severity>): <title> (<finding ids>)
- **Observed behavior:** <what failed>
- **Instructions for agent:** <one concern>
- **Verification:** <command and screenshot to recapture>

## Residual risks
- <what the simulator pass could not verify>
```

## Limits

- `audit` findings are advisory. Do not claim accessibility compliance from them.
- Native iOS checks cover contrast, element detection, hit region, description, and traits. They do not resize text. Large-text clipping is a manual screenshot check.
- Snapshot order is not observed VoiceOver focus order.
- Simulator audio, haptics, and the silent switch are not verified by this pass.
