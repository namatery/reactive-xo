# XO Villain AI

![Overview](./screenshots/pannel.png)

### Prereqs

- Node.js 20+
- Python 3.13+

### Run backend (FastAPI)

```bash
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt

# Optional (enables real AI villain)
export OPENROUTER_API_KEY="..."

uvicorn app.main:app --reload --port 8000
```

### Run frontend (Vue)

```bash
cd frontend
npm install
npm run dev
```

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`

### Notes

- **SQLite file**: `backend/xo.sqlite3` (created on first backend start)
- **API key**: set `OPENROUTER_API_KEY` (no key -> fallback insults + minimax moves)
