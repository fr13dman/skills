---
name: ios-adversarial-qa
description: Dogfoods and pressure-tests a mobile iOS or iPad app with agent-device. Use when asked to QA, dogfood, adversarially test, accessibility-audit, or stress-test an iOS app. Checks prerequisites, asks before installing missing skills or libraries, and delivers an interactive HTML report for review.
---

# iOS adversarial QA

Drive the installed app on a simulator the way a user would, then pressure the same flows. Findings come from what the running app does. Source reading can name screens and bundle identifiers for the coverage map. It is not evidence of a bug.

Do not change app code during the QA pass. Report first. Fix only when the user asks, and then re-run the same screens.

The review output is an interactive HTML page at `./dogfood-output/report.html`.

`<skill-dir>` is the directory that contains this `SKILL.md`.

## Prerequisites

Read [references/prerequisites.md](references/prerequisites.md) before installing or launching anything.

1. Run the check. It only reports what is present:

```bash
python3 <skill-dir>/scripts/check-prereqs.py
```

2. If every required tool and both companion skills are present, continue. The MCP server is optional.
3. If anything is missing, stop and ask the user for confirmation before installing. List each missing item, the command that would run, and what it changes.
4. Install only the items the user confirms:

```bash
python3 <skill-dir>/scripts/install-prereqs.py --confirmed --only <confirmed-items>
```

Pass `--agent cursor`, `--agent claude-code`, or `--agent codex` when that agent is the one running the pass.

5. Run the check again. Do not build or launch the app while a required tool is still missing.
6. If a companion skill is present, read it before judging accessibility or iOS layout. Use `accessibility-engineering` for WCAG interpretation. Do not run its browser audit scripts against the simulator. Use `mobile-ios-design` for hit targets, Dynamic Type, navigation, sheets, and iPad layout.

Command details live in [references/commands.md](references/commands.md). Read `agent-device help dogfood` and `agent-device help accessibility` at the start of a run, and follow those if a flag has changed.

## Setup

1. Create evidence folders before the first launch:

```bash
mkdir -p ./dogfood-output/screenshots ./dogfood-output/videos ./dogfood-output/traces ./dogfood-output/a11y
```

2. Choose devices.
   - Primary: an iPhone simulator on iOS 17 or later, so `audit` can run Apple's native checks.
   - Secondary, when the app supports iPad: a separate iPad simulator.
   - Pin each device by UDID. A shared name such as a model name can attach to the wrong booted simulator.
   - Give each device its own `--session` name. Never drive iPhone and iPad through the same session.

3. Build for that UDID, uninstall the bundle id, install the built `.app`, then open it. A fresh install is required for first-run gates.

```bash
xcodebuild -scheme <Scheme> -destination 'platform=iOS Simulator,id=<UDID>' -derivedDataPath /tmp/<app>-dogfood-dd build
xcrun simctl uninstall <UDID> <bundle-id>
xcrun simctl install <UDID> /tmp/<app>-dogfood-dd/Build/Products/Debug-iphonesimulator/<App>.app
agent-device boot --session <session> --platform ios --udid <UDID>
agent-device open <bundle-id> --session <session> --platform ios --udid <UDID> --foreground
```

Pass the same `--session`, `--platform ios`, and `--udid` on later commands. Record the UDID, OS, session name, bundle id, branch, and commit in the report.

## Coverage map

Before tapping, list the surfaces the pass must visit:

- Cold start, first-run gates, onboarding, and any permission prompts
- Each tab or top-level destination
- Pushed screens, sheets, alerts, and full-screen covers
- Primary actions, secondary actions, toggles, pickers, and segmented controls
- Empty, completed, locked, and error states
- Back button and edge-back swipe on pushed screens
- Sheet dismissal by swipe-down and by the explicit Done or Cancel control
- Persistence across `open <bundle-id> --relaunch`

Write the map into the plan or the report scope. Visit every item. Mark anything not reached as residual risk.

## Per-screen loop

Run stateful commands serially inside one session. Parallel taps pollute focus, sheets, and navigation.

On the first screen, and after each meaningful change:

1. `audit` first. It captures the screen itself.
2. `snapshot -i` next. Audit refs stay valid only until this snapshot.
3. `screenshot <path> --overlay-refs`.
4. Read the screenshot. Describe clipping, overlap, truncation, and contrast from the image, not from the tree alone.
5. Exercise each visible control once with `press <selector> --settle`. Prefer a label or identifier selector for replay. Use a fresh `@ref` only for exploration.
6. Confirm the result with the settled diff, `wait text "..." <ms>`, or `find text "..." exists`. A screenshot alone is not proof of a state change.

Audit covers the visible area only. On a long screen, `scroll down 0.8 --settle`, then audit again. One scroll saturates at 0.8 of the viewport.

Match an audit finding to a control by the printed name or identifier only when that name matches exactly one snapshot element. Otherwise match role and rect from `audit --json` and `snapshot -i --json`. Do not match by ref number. Act only on a unique element.

Pause a live timer before a deterministic audit or snapshot. A running countdown can keep `--settle` from going idle.

If `audit` fails with `native_audit_blocked_by_alert`, accept or dismiss the alert, then audit again. The first audit after install builds the XCTest runner and needs a long timeout.

A main-thread timeout or an audit that hangs is itself a high finding. Record the screen, the timeout, and the screenshot. Do not treat the hang as a tooling miss and skip the screen.

## Adversarial passes

After the functional sweep, pressure the app. Capture evidence for each failure.

| Pass | What to do | What counts as a finding |
| --- | --- | --- |
| Edge input | Turn related toggles off together, pick every segment, submit empty or contradictory choices | Blocked primary action, empty result, crash, or lost state |
| Rapid input | Tap Pause, Next, Skip, dismiss, and mode toggles back-to-back | Double presentation, stuck cover, dropped tap, frozen timer |
| Presentation handoff | Dismiss a sheet and immediately present another surface, including sheet to full-screen cover | `presentation is in progress`, missing destination, leftover sheet |
| Covered UI | Open a cover or sheet, then inspect the tree and the screenshot | Background controls still exposed or still hittable under the cover |
| Abort | Leave a flow mid-way with the close control | Unsaved completion recorded, or the screen fails to dismiss |
| Completion | Finish the flow and check the counters the other tabs show | Count, streak, or badge does not change, or uses the wrong grammar |
| Settings effect | Change a setting, open the screen it should affect, then change it back | The setting does not change runtime behavior |
| External links | Open each in-app browser link, then return with Back and with edge-back | Crash, double navigation chrome, or a stuck browser |
| Persistence | Relaunch and recheck saved progress and settings | State lost or duplicated |
| Dynamic Type | Record `settings text-size`, set `accessibility-extra-extra-extra-large`, relaunch, audit and screenshot key screens, then restore the recorded size | Clipped, truncated, overlapping, or unreadable controls |
| Appearance | Record the current appearance, set `settings appearance dark`, screenshot key screens, then restore | Unreadable system chrome, segmented controls, or text |
| iPad layout | On the iPad session, walk first launch, each tab, and the primary flow | Stretched controls, overlap, broken sheets, or covers |
| Reading order | Read `snapshot` without `-i` from top to bottom | Order disagrees with the visual order. Report it as likely, not as confirmed VoiceOver behavior |

Also inspect the snapshot for accessibility leaks: decorative images, raw asset names, duplicate child text, two controls with the same accessible name, missing selected state, and labels that are not human-readable.

Measure hit targets from snapshot rectangles. On iOS, a control smaller than 44 points on either axis is a finding. Record the measured size.

A control behind a full-screen presentation can still appear in `snapshot -i --json` with `hittable: true`. Use the screenshot to decide whether it is actually covered.

Coordinate taps are a last resort, after the snapshot shows no semantic target. Re-snapshot after the tap. A missed coordinate tap is not an app bug until a semantic press also fails.

Network failure on an external URL is not an app bug unless the app mishandles the failure. Say which one happened.

## Evidence rules

- Write each finding when it is observed. Include severity, screen, repro commands, expected behavior, actual behavior, and evidence paths.
- Interactive failures need the step screenshot and a short recording when motion or a race is the bug.
- Static failures can use one screenshot.
- Keep commands reproducible. Use selectors, not guessed coordinates.
- Do not delete screenshots, videos, traces, or the report during the session.
- Restore text size and appearance before closing. Close each session, and shut the simulator down only if this run booted it for the pass.

Severity:

- **Critical:** crash, data loss, or a blocked core flow
- **High:** a major feature is broken, unusable, or hangs
- **Medium:** friction, a workaround, or an accessibility failure on a primary control
- **Low:** polish, copy, or a secondary leak

Categories: visual, functional, UX, content, performance, diagnostics, accessibility.

## Report

Write the comprehensive findings to `./dogfood-output/report.json` using the schema in [references/report-html.md](references/report-html.md). Write the same content to `./dogfood-output/report.md`.

Include date, bundle id, branch, commit, tool version, devices, sessions, scope, severity counts, phase results, coverage, and residual risks.

Each finding needs an id, severity, category, title, screen, measured evidence where relevant, repro commands, expected result, actual result, and file paths. Confirm every referenced file exists.

After the findings, add recommended actions an agent can implement. Keep one concern per action. Name the observed behavior, the verification command that should pass after a fix, and the evidence to recapture. Do not bundle unrelated screens into one action.

Then build the review page:

```bash
python3 <skill-dir>/scripts/build-report.py ./dogfood-output/report.json ./dogfood-output/report.html
```

Open `./dogfood-output/report.html` for review when a browser is available. Point the user at that page. Keep the chat summary short: severity counts, the HTML path, and anything the pass could not cover.

If no issues are found, report the coverage completed and the residual risks. Do not claim the app is bug-free.

Residual risks to state when they were not tested: physical-device haptics and audio, live VoiceOver swipe order, and long real-time playback that was paused for deterministic capture.

## After the report

Stop and give the user the HTML report to review. Plan and implement fixes only when asked.

When fixes are later verified, rebuild, reinstall, and replay the same screen, setting, and device that produced the finding. Recapture the same screenshot name, update the report, and rebuild the HTML page so before and after can be compared.
