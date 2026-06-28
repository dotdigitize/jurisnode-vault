# Windows Install

SPDX-License-Identifier: Apache-2.0

This guide covers a local Windows 11 setup for JurisNode Vault.

## Windows 11 Setup

Use a current Windows 11 system with a user account that can install developer tools. Run the commands below in PowerShell unless noted otherwise.

## Install Git

Install Git for Windows from `https://git-scm.com/download/win`. After installation, confirm:

```powershell
git --version
```

## Install Python 3.11 or 3.12

Install Python from `https://www.python.org/downloads/windows/`. During installation, enable the option to add Python to `PATH`.

Confirm:

```powershell
python --version
pip --version
```

## Install Node.js LTS

Install Node.js LTS from `https://nodejs.org/`.

Confirm:

```powershell
node --version
npm --version
```

## Install Ollama for Windows

Install Ollama for Windows from `https://ollama.com/download`. Start Ollama and confirm it responds:

```powershell
ollama --version
```

Pull the local models:

```powershell
ollama pull gemma4:e4b
ollama pull gemma4:e2b
ollama pull embeddinggemma:latest
```

## Clone Repository

```powershell
git clone https://github.com/dotdigitize/jurisnode-vault.git
cd jurisnode-vault
```

## Backend Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m backend.seed_data
uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

Leave this terminal running.

## Frontend Setup

Open a second PowerShell terminal in the repository directory:

```powershell
npm install
npm run dev
```

## Browser

Open:

```text
http://localhost:5173
```

## Troubleshooting

### Ollama Not Running

If the backend cannot reach Ollama, start Ollama from the Windows Start menu or run:

```powershell
ollama serve
```

Then confirm `http://localhost:11434` is available.

### Models Missing

If model calls fail because a model is missing, pull the configured models again:

```powershell
ollama pull gemma4:e4b
ollama pull gemma4:e2b
ollama pull embeddinggemma:latest
```

### Port 8000 In Use

If `uvicorn` reports that port `8000` is already in use, stop the other process or run the backend on another local port:

```powershell
uvicorn backend.server:app --host 127.0.0.1 --port 8001
```

If you change the backend port, update any frontend configuration that points to the API.

### Port 5173 In Use

If Vite reports that `5173` is in use, it may offer another port automatically. Use the URL shown in the terminal, or run:

```powershell
npm run dev -- --port 5174
```

### Python Path Problems

If `python` is not found, reinstall Python and enable the `PATH` option, or use the Python launcher:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
python --version
```

### PowerShell Execution Policy Issues

If PowerShell blocks virtual environment activation, run:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Then reopen PowerShell and activate:

```powershell
.venv\Scripts\activate
```

### npm Dependency Problems

If dependencies fail to install, confirm Node.js LTS is installed and retry:

```powershell
node --version
npm --version
npm install
```

For persistent issues, remove `node_modules` and reinstall:

```powershell
Remove-Item -Recurse -Force node_modules
npm install
```
