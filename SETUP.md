# Setup

SPDX-License-Identifier: Apache-2.0

JurisNode Vault is designed to run locally. No external model API is required by default.

## Linux Development Installation

Install Python 3.11 or 3.12, Node.js LTS, Git, and Ollama for your distribution.

```bash
git clone https://github.com/dotdigitize/jurisnode-vault.git
cd jurisnode-vault
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm install
```

Pull the local Ollama models:

```bash
ollama pull gemma4:e4b
ollama pull gemma4:e2b
ollama pull embeddinggemma:latest
```

Seed the fictional dummy documents:

```bash
python -m backend.seed_data
```

Run the backend:

```bash
uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

In a second terminal, run the frontend:

```bash
npm run dev
```

Open `http://localhost:5173`.

## Windows Installation

For a full Windows 11 walkthrough, see [WINDOWS_INSTALL.md](WINDOWS_INSTALL.md).

Short version:

```powershell
git clone https://github.com/dotdigitize/jurisnode-vault.git
cd jurisnode-vault
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m backend.seed_data
uvicorn backend.server:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```powershell
npm install
npm run dev
```

Open `http://localhost:5173`.

## Local Configuration

Copy `.env.example` to `.env` if you need to change model names or local paths.

The default database path is `data/jurisnode_vault.db`. The sample files are fictional dummy legal documents and should not be confused with real client records.
