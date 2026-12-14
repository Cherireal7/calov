# Read-only morning briefing

Calov remains the voice interface. n8n refreshes a private briefing cache through one scoped endpoint. No language-model tokens are needed for this workflow.

The workflow combines local tasks with up to five unread Gmail subjects and fifteen primary-calendar events. Google requires the existing Calov read-only OAuth connection; missing connections and failures remain explicit. Email content cannot instruct the workflow to run tools.

## Local setup

Node 24 and Python 3 are required. n8n 2.50.9 is pinned because the npm distribution supports 2.x; this is not a claim to run the newest Docker release.

```sh
npm install --prefix "$HOME/Library/Application Support/Calov/n8n-runtime" n8n@2.50.9 --no-audit --no-fund
python3 automation/n8n/manage.py provision
python3 automation/n8n/manage.py test
python3 automation/n8n/manage.py start
```

Use Node 24 for installation as well as execution: native modules are tied to the Node version. If npm falls back to compiling native modules and reports `No module named distutils`, use an isolated build Python with setuptools, then rerun installation:

```sh
python3 -m venv "$HOME/Library/Application Support/Calov/n8n-build-python"
"$HOME/Library/Application Support/Calov/n8n-build-python/bin/pip" install setuptools
npm_config_python="$HOME/Library/Application Support/Calov/n8n-build-python/bin/python" fnm exec --using 24.22.3 npm install --prefix "$HOME/Library/Application Support/Calov/n8n-runtime" n8n@2.50.9 --no-audit --no-fund
```

The helper detects the local fnm Node 24.22.3 installation; otherwise run it with Node 24 on PATH. Start Calov first. The n8n editor listens only at http://localhost:5678. Complete its local owner setup when prompted. Stop n8n with Ctrl+C in its terminal. It is a separate optional process: Calov's Stop button does not stop this terminal. No login service is installed.

The imported workflow is inactive, and its 08:00 Africa/Addis_Ababa schedule node is disabled. After a successful manual execution, enable that node and publish the workflow in n8n. Both Calov and n8n must be running and the Mac awake; an office server can later run the scheduler continuously. Do not expose either local service directly to the internet.

Connect Google using Calov's existing helper:

```sh
.venv/bin/python scripts/connect.py google --client-file /path/to/google-desktop-oauth.json
```

Say **“refresh my connected briefing”** for an immediate refresh, or **“morning briefing”** to hear a cache no older than two hours. Older caches fall back to current local tasks and explain that connected data needs refreshing.

## Credential boundary

The provisioner imports a separate header credential into n8n and removes its temporary plaintext file. The credential grants only `GET /api/automation/briefing`; it cannot create tasks or access other Calov endpoints. Google tokens stay in macOS Keychain. n8n's private database and encryption configuration live under Calov's application-support directory; preserve them together when backing up.

Execution payload saving is disabled in the supplied workflow. Calov's private briefing cache contains email subjects and calendar titles with file mode 0600. Manual CLI test output can contain those titles: do not publish it. The workflow JSON contains no credentials or personal data.

## Local validation

The workflow was imported and executed successfully with n8n 2.50.9 on Node 24.22.3. Calov returned explicit disconnected Google states. This verifies transport, scoped authentication and workflow execution; live Google data still requires OAuth sign-in. The schedule remains disabled.
