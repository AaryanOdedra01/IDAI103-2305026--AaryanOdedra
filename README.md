# AgroNova

**Live app** · https://idai103-2305026--aaryanodedra-34cmkhkv29zshnn5ppq4bl.streamlit.app/ 
<!-- After deployment, replace the line above with [Open AgroNova](https://YOUR-SUBDOMAIN.streamlit.app/). -->

**Aaryan Odedra** · IBCP Year 1 · CRS Artificial Intelligence  
Generative AI · Formative Assessment 2

AgroNova is a field planner for growers in India, Ghana and Canada. It turns a few facts about a field into a checklist for the next visit, a set of questions for an agricultural adviser and a short list of sources to check. A grower can keep the note on a phone or print it for a conversation at a local extension office.

![AgroNova Field desk with a farm illustration, five focus cards and an editable field profile](docs/screenshots/field-desk-desktop.png)

## Try a field visit

1. Open **Field desk** and select **Soil & nutrients**. Keep the example soybean field near Beed or enter another crop and location.
2. Enter a measured pH of **6.2** for this example. In a real note, leave it blank if no measurement is available.
3. Select **Create my field note**. Read the pH interpretation and check which sampling details the laboratory needs.
4. Tick **Step 1**. The progress bar updates, and the downloaded Markdown file keeps the check mark.
5. Choose **Save to notebook**. Open **Notebook** to revisit the plan or download your notes before closing the session.

![A soil note with one completed step, reasons for each action and questions for a laboratory](docs/screenshots/field-note.png)

## What each tool does

| Focus | Example input | How the plan changes |
| --- | --- | --- |
| Crop choices | Rainfed maize near Tamale | Compares the planting window, water availability and local maturity groups. |
| Crop health | Curled leaves during vegetative growth | Prompts the grower to photograph both sides of the leaf and document where symptoms occur. |
| Weather & timing | Frost risk before tomato harvest near Guelph | Directs the grower to the national weather service and asks whether the bulletin covers transport time. |
| Soil & nutrients | A soil report with pH but missing units | Explains the measured pH and identifies details to check with the laboratory. |
| Sustainable practices | Crop residues also needed for livestock | Accounts for feed needs before planning a small comparison plot. |

## Six pages

| Page | What you can do |
| --- | --- |
| **Field desk** | Select a focus, change the example field, add observations and create a three-step guided note in English. |
| [Live AI](docs/screenshots/live-ai.png) | See connection status. With a configured server, ask a free-form question and request English, Hindi, Marathi or French. Model quality and language support vary. |
| [Notebook](docs/screenshots/notebook.png) | Track progress, reopen saved notes, export Markdown or download a JSON record with feedback. |
| [Sources](docs/screenshots/sources.png) | Filter ten reference entries by region and topic. Follow the links to original publications or weather portals. Global references remain visible alongside local ones. |
| [Validation lab](docs/screenshots/validation-lab.png) | Compare original and refined prompts, run six regional cases, review answers and record device observations. |
| [About](docs/screenshots/about.png) | Read the project purpose, assessment details and limits. |

The landscape uses an original SVG with moving clouds, birds, grain and turbine blades. The cards respond to hover and selection. The layout adapts to [tablet](docs/screenshots/field-desk-768.png) and [phone](docs/screenshots/field-desk-390.png) widths and follows the browser’s reduced-motion setting.

## How answers are produced

**Guided notes** work without an API key. Python rules use the selected focus, crop, location, stage, water, priorities and relevant soil measurements. A small set of keywords can change the suggested observations. A question outside these rules may receive a general checklist. The exported record identifies guided mode with `live_model_request: false`.

**Live AI** is optional. When configured, the app sends the field details, question and topic-specific source extracts to a compatible chat server on submission. It requests a structured response and checks the summary, step and reason pairs, cautions and source IDs. It rejects incomplete output, unknown reference IDs and some common dose formats. These checks cannot establish factual accuracy. A failed request displays an error and creates no new model record.

The reference collection includes ICAR, the India Meteorological Department, Ghana’s Ministry of Food and Agriculture and Meteorological Agency, Ontario agricultural guidance, Environment and Climate Change Canada and FAO. Extracts are stored in the project and have a review date. Weather links open the original service. AgroNova does not fetch forecasts, diagnose disease or calculate chemical application rates. Confirm local decisions with an agricultural adviser.

## Assessment and evidence

The [validation plan](docs/validation-plan.md) specifies six scenarios and their review questions. In the lab, run both versions of a question against the same context, then compare the outputs against an original source. For a model experiment, change one setting at a time. The guided mode disables model settings.

- **Generation record** downloads the field, response and matching references. Successful model records also include the prompt, raw answer and available generation metadata.
- **Export all validation runs** includes the actual test mode and any human review. An unchecked item remains unresolved.
- **Export device checks** saves observations entered by the tester.
- [Verification notes](docs/verification.md) distinguish automated checks from live model and field evaluation.

## Privacy and storage

The app keeps notes, feedback and lab runs in the current Streamlit session. Download anything you need before refreshing or closing the tab. A hosted app processes form inputs on its server. Live requests also send relevant inputs to the configured model server. Use fictional classroom examples, avoid personal details and check exports before sharing them.

## Run locally

Use Python 3.11 or 3.12. On Windows, extract the project and double-click **Start AgroNova.cmd**. The first run installs dependencies. Alternatively, run these commands from the folder containing `app.py` in an activated Python environment.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Run the tests with `python -m unittest discover -s tests -q`. The API tests use a temporary local fixture and require no credentials.

## Project files

| Path | Purpose |
| --- | --- |
| [app.py](app.py) | Streamlit navigation, field inputs, feedback and exports |
| [agronova/planner.py](agronova/planner.py) | Guided planning rules |
| [agronova/knowledge.py](agronova/knowledge.py) | Tools, source extracts and six assessment cases |
| [agronova/engine.py](agronova/engine.py) | Validation, optional model connection and note formatting |
| [assets](assets/) | Interface styling and animated farm illustration |
| [tests](tests/) | Automated interface, planning and server-response checks |
| [DEPLOY.md](DEPLOY.md) | Publishing, optional server configuration and troubleshooting |
