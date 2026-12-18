# AgroNova verification

Tested on 18 December 2026 using Windows, Python 3.11 and Streamlit 1.68.0.

## Automated checks

Run `python -m unittest discover -s tests -q` in the installed environment, or `"Start AgroNova.cmd" --check` from Windows Command Prompt.

The suite passed 35 tests. These cover the six pages, 15 country and tool combinations, input limits, soil pH, context changes, checklist exports, session feedback, editing, the review form, device log validation and the Live AI setup screen.

A synthetic HTTP server exercised the model client and the Live AI form without external credentials. Tests covered structured response handling, malformed responses, invalid citations, connection failure, rate limiting, output truncation and key exclusion from the test export. A successful fixture request tests the connection logic. It provides no evidence about real model quality.

## Browser observations

Headless Chrome ran at widths of 1,340, 768, 390 and 320 pixels. These were browser viewport checks on one Windows computer. The [browser record](screenshots/browser-check.json) identifies the version, capture time and screenshots.

- The field page fit the four widths without horizontal page scrolling.
- Selecting each farming tool changed its active state. The mobile Live AI page returned to Field desk.
- The turbine rotated with motion enabled and stopped with reduced motion enabled.
- A measured pH of 6.2 produced an acidic reading. A checked step persisted in the notebook and the downloaded Markdown note. Editing retained the measured pH.
- A guided validation case ran and the review form saved its state. Test data remained in the temporary browser session.

## Remaining evidence

This package contains no real model transcript, published deployment URL, physical phone trial or farmer interviews. For model evaluation, connect an approved server and follow the [validation plan](validation-plan.md). Record only observations you actually make. Review source relevance, scientific accuracy and language quality separately.
