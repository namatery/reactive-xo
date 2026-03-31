from __future__ import annotations

import datetime as dt

from app.db.models import Game, Message
from app.game.engine import check_winner, parse_board


def game_state(game: Game) -> dict:
    cells = parse_board(game.board)
    res = check_winner(cells)
    return {
        "gameId": game.id,
        "board": cells,
        "next": game.next_player,
        "status": game.status,
        "winner": game.winner,
        "winningLine": list(res.line) if res and res.line else None,
    }


def iso(dtobj: dt.datetime) -> str:
    if dtobj.tzinfo is None:
        return dtobj.replace(tzinfo=dt.UTC).isoformat()
    return dtobj.isoformat()


def msg_out(msg: Message) -> dict:
    return {
        "id": msg.id,
        "role": msg.role,
        "text": msg.text,
        "createdAt": iso(msg.created_at),
        "situation": msg.situation,
    }

