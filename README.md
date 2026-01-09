# Prisoner's Dilemma Web App (FastAPI)

A simple, mobile-friendly game where friends join a room. The host starts rounds, two players are picked, and each chooses to Cooperate or Defect. Scores update live via WebSockets.

## Features
- FastAPI backend with Jinja2 templates
- Mobile-first UI using Tailwind (CDN)
- Room creation/join with short codes
- Host-controlled rounds; random player pairing
- Live updates over WebSockets

## Payoff Matrix
- Cooperate / Cooperate: +3 / +3
- Cooperate / Defect: +0 / +5
- Defect / Cooperate: +5 / +0
- Defect / Defect: +1 / +1

## Quick Start

```bash
# Create a virtual environment (macOS)
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload
```

# Run the server 2 
```
python3 -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 to create or join a room.

## Deploy (Free)

### Option A: Render (recommended)
- Push this repo to GitHub.
- Create a new Web Service on Render and connect your repo.
- Environment: Python
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Auto Deploy: On

You can alternatively commit `render.yaml` (already included) and click “New +” → “Blueprint” on Render to auto-create the service.

Notes:
- WebSockets are supported on Render Web Services.
- Free plan may sleep after inactivity; visits wake it up.

### Option B: Fly.io (alternative)
- Install `flyctl` and run `fly launch` in the project folder.
- Choose a name and region; let it create a Dockerfile.
- Deploy with `fly deploy`. The app will be reachable at `https://<app>.fly.dev` and supports WebSockets.

### Option C: Replit (quick demo)
- Import the repo into Replit Python.
- Add a `.replit` run command: `uvicorn app.main:app --host 0.0.0.0 --port 8080`.
- Expose the repl URL; WebSockets work for basic demos.

Custom domains: After deployment, add your domain in the provider’s dashboard and point DNS accordingly.

## Notes
- State is in-memory; restarting the server resets rooms and scores.
- Use the host button in a room to start rounds.
- When selected, players see Cooperate/Defect buttons on their phones.
