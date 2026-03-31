from __future__ import annotations

from collections import defaultdict, deque
from typing import Deque

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.schemas import (
    ChatRequest,
    ChatResponse,
    CreateGameResponse,
    GameListResponse,
    TurnRequest,
    TurnResponse,
)
from app.api.utils import game_state, msg_out
from app.db.init_db import init_db
from app.db.models import Game, Message, Move
from app.db.session import db_session
from app.game.engine import apply_move, best_move, check_winner, legal_moves, parse_board
from app.llm.provider import villain_llm
from app.settings import settings

app = FastAPI(title="XO Villain API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    # Dev: allow Vite on any localhost/127.* port (5173, 5174, etc.)
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Very simple in-memory limiter for dev: max 60 requests / 60s per IP.
_hits: dict[str, Deque[float]] = defaultdict(deque)


def _rate_limit(request: Request) -> None:
    import time

    ip = request.client.host if request.client else "unknown"
    now = time.time()
    window = 60.0
    limit = settings.request_rate_limit_per_minute
    q = _hits[ip]
    while q and (now - q[0]) > window:
        q.popleft()
    if len(q) >= limit:
        raise HTTPException(status_code=429, detail="Too many requests")
    q.append(now)


@app.on_event("startup")
def _startup() -> None:
    init_db()


def get_db() -> Session:
    yield from db_session()


def _system(db: Session, game: Game, text: str, situation: str | None = None) -> Message:
    msg = Message(game_id=game.id, role="system", text=text, situation=situation)
    db.add(msg)
    db.flush()
    return msg


def _villain(db: Session, game: Game, text: str, situation: str | None = None) -> Message:
    msg = Message(game_id=game.id, role="villain", text=text, situation=situation)
    db.add(msg)
    db.flush()
    return msg


def _player(db: Session, game: Game, text: str) -> Message:
    msg = Message(game_id=game.id, role="player", text=text, situation="free_chat")
    db.add(msg)
    db.flush()
    return msg


def _finish_game_if_needed(db: Session, game: Game) -> tuple[str | None, list[int] | None]:
    cells = parse_board(game.board)
    res = check_winner(cells)
    if not res:
        return None, None
    game.status = "finished"
    game.winner = res.winner
    return res.winner, list(res.line) if res.line else None


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "llmEnabled": villain_llm.enabled()}


@app.get("/api/games", response_model=GameListResponse)
def list_games(request: Request, limit: int = 30, db: Session = Depends(get_db)) -> dict:
    _rate_limit(request)
    limit = max(1, min(100, int(limit)))
    games = db.scalars(select(Game).order_by(Game.created_at.desc()).limit(limit)).all()
    return {
        "games": [
            {
                "gameId": g.id,
                "createdAt": g.created_at.isoformat(),
                "status": g.status,
                "winner": g.winner,
            }
            for g in games
        ]
    }


@app.post("/api/games", response_model=CreateGameResponse)
async def create_game(request: Request, db: Session = Depends(get_db)) -> dict:
    _rate_limit(request)
    game = Game()
    db.add(game)
    db.flush()

    welcome = _villain(db, game, "Welcome to your doom, little X. I am inevitable.", situation="system")
    note = (
        "LLM enabled. I'll be rude *and* eloquent."
        if villain_llm.enabled()
        else "LLM disabled (no key). I'll still trash-talk you the old-fashioned way."
    )
    _system(db, game, note, situation="system")
    db.commit()

    return {"state": game_state(game), "messages": [msg_out(welcome)] + [msg_out(m) for m in game.messages if m.id != welcome.id]}


@app.get("/api/games/{game_id}")
def get_game(game_id: str, request: Request, db: Session = Depends(get_db)) -> dict:
    _rate_limit(request)
    game = db.get(Game, game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    msgs = db.scalars(select(Message).where(Message.game_id == game.id).order_by(Message.created_at.asc())).all()
    return {"state": game_state(game), "messages": [msg_out(m) for m in msgs]}


@app.post("/api/games/{game_id}/turn", response_model=TurnResponse)
async def take_turn(game_id: str, body: TurnRequest, request: Request, db: Session = Depends(get_db)) -> dict:
    _rate_limit(request)
    game = db.get(Game, game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    if game.status != "active":
        raise HTTPException(status_code=409, detail="Game is finished")
    if game.next_player != "x":
        raise HTTPException(status_code=409, detail="Not your turn")

    events: list[Message] = []

    try:
        game.board = apply_move(game.board, "x", body.index)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    db.add(Move(game_id=game.id, player="x", cell_index=body.index))
    game.next_player = "o"

    winner, _ = _finish_game_if_needed(db, game)
    if winner:
        situation = "player_wins" if winner == "x" else "draw"
        text = await villain_llm.comment(situation)  # type: ignore[arg-type]
        events.append(_villain(db, game, text, situation=situation))
        db.commit()
        return {"state": game_state(game), "events": [msg_out(m) for m in events]}

    # Villain reacts to player move
    events.append(_villain(db, game, await villain_llm.comment("player_move"), situation="player_move"))

    # Villain plays
    cells = parse_board(game.board)
    lm = legal_moves(game.board)
    board_compact = "".join("." if c is None else c.upper() for c in cells)
    chosen = await villain_llm.choose_move(board_compact=board_compact, legal_moves=lm)

    ai = chosen.move if chosen else -1
    if ai not in lm:
        ai = best_move(game.board, villain="o")
    if ai < 0:
        _finish_game_if_needed(db, game)
        db.commit()
        return {"state": game_state(game), "events": [msg_out(m) for m in events]}

    game.board = apply_move(game.board, "o", ai)
    db.add(Move(game_id=game.id, player="o", cell_index=ai))
    game.next_player = "x"

    winner2, _ = _finish_game_if_needed(db, game)
    if winner2:
        situation2 = "villain_wins" if winner2 == "o" else "draw"
        events.append(_villain(db, game, await villain_llm.comment(situation2), situation=situation2))  # type: ignore[arg-type]
        db.commit()
        return {"state": game_state(game), "events": [msg_out(m) for m in events]}

    if chosen and chosen.move == ai and chosen.text:
        events.append(_villain(db, game, chosen.text, situation="villain_move"))
    else:
        events.append(_villain(db, game, await villain_llm.comment("villain_move"), situation="villain_move"))
    db.commit()
    return {"state": game_state(game), "events": [msg_out(m) for m in events]}


@app.post("/api/games/{game_id}/chat", response_model=ChatResponse)
async def chat(game_id: str, body: ChatRequest, request: Request, db: Session = Depends(get_db)) -> dict:
    _rate_limit(request)
    game = db.get(Game, game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    text = (body.text or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Empty message")
    if len(text) > settings.max_chat_chars:
        raise HTTPException(status_code=400, detail=f"Message too long (max {settings.max_chat_chars})")

    events: list[Message] = []
    events.append(_player(db, game, text))
    reply = await villain_llm.comment("free_chat", user_text=text)
    events.append(_villain(db, game, reply, situation="free_chat"))
    db.commit()
    return {"events": [msg_out(m) for m in events]}

