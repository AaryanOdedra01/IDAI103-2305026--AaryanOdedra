# Publish AgroNova and connect Live AI

**Start with Field desk.** Publishing the planner requires no API, billing details or AI account. The separate **Live AI** page becomes available for questions when the app owner configures a compatible server. The model runs separately from Streamlit.

## 1. Open the app on Windows

1. Extract the ZIP to a normal folder. Open the folder containing `app.py`.
2. Double-click **Start AgroNova.cmd**. The first start creates a Python environment and installs the packages listed in `requirements.txt`. Use Python 3.11 or 3.12.
3. Leave that window open. Go to [AgroNova on this computer](http://127.0.0.1:8532). Press Ctrl+C in the launcher window to stop it. If the preview is already running, open the link directly.
4. If automatic setup fails, open a terminal in that folder and run the following commands with Python on the system path.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8532
```

## 2. Put the project on GitHub

1. Create a repository named `agronova-fa2` or open your existing AgroNova repository. Suggested description — “A Streamlit field planner for India, Ghana and Canada with guided checklists, sources and an optional live AI validation lab.”
2. Follow the visibility requirements of your school. A public repository makes your name, screenshots and files publicly readable. Keep it private if sharing is limited to assessors. The project already contains a README and a Python ignore file, so leave GitHub's automatic file creation options off when starting a new repository.
3. In the repository choose **Add file → Upload files** or **uploading an existing file** for an empty repository. Drag the **contents** of the extracted folder together. Preserve every subfolder. For an update, replace existing files at the same paths. Commit to `main` if that is the deployment branch.
4. Verify the following structure on GitHub. If hidden files were skipped, enable **View → Show → Hidden items** in Windows Explorer. You can also use GitHub Desktop to commit the folder. Keep any real `secrets.toml`, local environments, exports and credentials out of GitHub.

```text
app.py
requirements.txt
README.md
DEPLOY.md
Start AgroNova.cmd
.gitignore
.streamlit/
    config.toml
    secrets.toml.example
agronova/
    __init__.py
    engine.py
    planner.py
    knowledge.py
assets/
    landscape.svg
    style.css
docs/
    validation-plan.md
    verification.md
    screenshots/    (all PNGs and the browser check record)
tests/
    test_app.py
    test_engine.py
```

Check that the README shows the two main screenshots. If either is missing, compare its exact lowercase path under `docs/screenshots/`. A ZIP uploaded as a single file will not run.

## 3. Deploy the guided app first

1. In [Streamlit Community Cloud](https://share.streamlit.io/) choose **Create app** and the option to deploy from GitHub.
2. Select the repository, the branch that contains your files (usually `main`) and **Main file path** `app.py`. Choose an available subdomain.
3. In **Advanced settings**, select Python **3.12** or **3.11**. Leave Secrets empty for guided use. Choose **Deploy**. See [Streamlit deployment instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).
4. Test **Field desk → Create my field note → Save to notebook**. Open **Live AI** and expect the connection message. Copy the app’s actual URL into the second content line of `README.md`. Check access from an assessor’s perspective before submitting.
5. Future updates go to the same repository, branch and file paths. Refresh the deployed app after Streamlit finishes rebuilding. If you see an import or missing file error, open **Manage app** to inspect the logs.

## 4. Choose the optional AI connection

Use an endpoint approved by your school for student use. No particular commercial provider is required by this code. A key alone cannot identify the server or model. The owner needs all three settings below.

| Setting | Value to obtain |
| --- | --- |
| `AGRONOVA_MODEL_URL` | The API base URL, typically ending in `/v1`. The app adds `/chat/completions` itself. |
| `AGRONOVA_MODEL` | Exact served model ID, including any required organisation prefix. |
| `AGRONOVA_MODEL_KEY` | A server-issued bearer token for this app. Remote servers require HTTPS and a key. |

The server must accept the OpenAI-compatible Chat Completions protocol, system and user messages, `temperature`, `max_tokens`, `stream: false` and `response_format: {"type":"json_object"}`. It must return the JSON answer as a string in `choices[0].message.content`. Other protocols require an adapter. The code checks the model response for the following structure.

```json
{
  "summary": "A concise explanation.",
  "actions": [{"step": "An observation to make.", "why": "Why it matters."}],
  "questions": ["What is still unknown?"],
  "cautions": ["What needs local verification?"],
  "source_ids": []
}
```

### If the school already runs a compatible server

Ask the administrator to configure an app-specific token in the private hosting settings. Skip to section 5. A school-only intranet address will only work if the Streamlit host can reach it.

### If the school hosts its own model

An administrator can use [vLLM online serving](https://docs.vllm.ai/en/latest/serving/online_serving/) on suitable school-managed infrastructure. Follow the [installation guide](https://docs.vllm.ai/en/latest/getting_started/installation/) for the host hardware. Choose an approved instruction model with a chat template and structured JSON support. The following is a template for the server administrator, with the model path replaced by the installed model directory.

```sh
vllm serve /path/to/approved-instruct-model --host 127.0.0.1 --port 8000 --served-model-name school-model
```

Keep the raw server on loopback. For a remote deployment, place an authenticated HTTPS gateway in front of it, restrict the exposed path to the required chat endpoint, issue an app-specific bearer token, set rate limits and review data retention. Protect the app itself if access is limited to the class. Keep the server running independently. See the [vLLM serve options](https://docs.vllm.ai/en/latest/cli/serve/).

If Streamlit and the model both run on the same managed computer, the administrator can instead use `http://127.0.0.1:8000/v1` with model ID `school-model` and omit the key for a loopback-only server that requires none. A deployed Streamlit app cannot reach a laptop by using that address.

## 5. Add the settings privately

For a deployed app, open **App settings → Secrets** in the Streamlit workspace. Paste the three lines below, replace the examples with actual values and save. For initial deployment, the same settings go in **Advanced settings → Secrets**. See [Streamlit secrets management](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management).

```toml
AGRONOVA_MODEL_URL = "https://ai.school.example/v1"
AGRONOVA_MODEL = "school-model"
AGRONOVA_MODEL_KEY = "replace-with-a-server-issued-key"
```

For a local app, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` in the project, edit the copy privately and restart Streamlit. Environment variables of the same names take priority. Never paste a key into chat, the question box, the README, screenshots or version control. Replace a key immediately if it was exposed.

## 6. Verify a real response

1. Open **Live AI**. The configured form means the settings passed initial checks. Network access is tested only when you submit.
2. Use a fictional crop and town. Ask “Which observations should I record before asking about curled leaves?” and choose **Send to Live AI**.
3. Open **Generation record** and check the model name, elapsed time, finish reason and `live_model_request`. Review the source links. Download the evidence privately.
4. In **Validation lab** select **Live AI**. Run the same case at two temperatures while holding the other settings fixed. Compare each answer against the source and record your own review. Guided runs cannot show model behaviour.

| Symptom | What to check |
| --- | --- |
| Waiting for a connection | Confirm spelling and top-level TOML keys. Restart after creating a new local secrets file. |
| Connection rejected | Ask the administrator to check the bearer token and gateway permissions. |
| Timeout or server unavailable | Confirm that the app host can reach the server and that the model is running. |
| Incomplete or unreadable answer | Verify JSON mode and the chat template. Try a shorter prompt or a higher output limit in the lab. |
| Server busy | Wait before retrying. Check the app quota with the administrator. |
| Missing asset or module | Preserve the original directory structure and filename case. Check `assets/`, `agronova/` and `requirements.txt` on the deployment branch. |
