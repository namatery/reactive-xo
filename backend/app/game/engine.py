from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Player = Literal["x", "o"]
Winner = Literal["x", "o", "draw"]

WINNING_LINES: tuple[tuple[int, int, int], ...] = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


@dataclass(frozen=True)
class GameResult:
    winner: Winner
    line: tuple[int, int, int] | None


def parse_board(board: str) -> list[str | None]:
    if len(board) != 9:
        raise ValueError("board must be 9 chars")
    out: list[str | None] = []
    for ch in board:
        if ch == ".":
            out.append(None)
        elif ch in ("x", "o"):
            out.append(ch)
        else:
            raise ValueError("board contains invalid char")
    return out


def board_to_string(cells: list[str | None]) -> str:
    if len(cells) != 9:
        raise ValueError("cells must be length 9")
    return "".join("." if c is None else c for c in cells)


def check_winner(cells: list[str | None]) -> GameResult | None:
    for a, b, c in WINNING_LINES:
        if cells[a] and cells[a] == cells[b] == cells[c]:
            return GameResult(winner=cells[a], line=(a, b, c))  # type: ignore[arg-type]
    if all(x is not None for x in cells):
        return GameResult(winner="draw", line=None)
    return None


def apply_move(board: str, player: Player, index: int) -> str:
    if index < 0 or index > 8:
        raise ValueError("index must be 0..8")
    cells = parse_board(board)
    if cells[index] is not None:
        raise ValueError("cell already taken")
    cells[index] = player
    return board_to_string(cells)


def legal_moves(board: str) -> list[int]:
    cells = parse_board(board)
    return [i for i, v in enumerate(cells) if v is None]


def _minimax(cells: list[str | None], is_max: bool) -> int:
    res = check_winner(cells)
    if res:
        if res.winner == "o":
            return 10
        if res.winner == "x":
            return -10
        return 0

    scores: list[int] = []
    for i in range(9):
        if cells[i] is None:
            cells[i] = "o" if is_max else "x"
            scores.append(_minimax(cells, not is_max))
            cells[i] = None

    return max(scores) if is_max else min(scores)


def best_move(board: str, villain: Player = "o") -> int:
    if villain != "o":
        raise ValueError("only villain='o' supported")
    cells = parse_board(board)
    if check_winner(cells):
        return -1

    best_score = -10_000
    best_idx = -1
    for i in range(9):
        if cells[i] is None:
            cells[i] = "o"
            score = _minimax(cells, is_max=False)
            cells[i] = None
            if score > best_score:
                best_score = score
                best_idx = i
    return best_idx

