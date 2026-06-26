# Setup

These commands target Ubuntu development.

```bash
sudo apt update
sudo apt install -y git curl build-essential pkg-config libssl-dev python3 python3-venv python3-pip nodejs npm gh
```

Optional Tauri GUI dependencies:

```bash
sudo apt install -y libwebkit2gtk-4.1-dev libayatana-appindicator3-dev librsvg2-dev patchelf
```

Clone and install:

```bash
git clone https://github.com/dotdigitize/jurisnode-vault.git
cd jurisnode-vault
cp .env.example .env
npm install
cd sidecar-engine
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
```

Run the backend:

```bash
uvicorn src.server:app --host 127.0.0.1 --port 8080 --reload
```

Run the frontend in another terminal:

```bash
npm run dev
```
