from __future__ import annotations

from pydantic import BaseModel, Field


class GameState(BaseModel):
    gameId: str
    board: list[str | None] = Field(..., min_length=9, max_length=9)
    next: str
    status: str
    winner: str | None = None
    winningLine: list[int] | None = None


class ChatMessage(BaseModel):
    id: int
    role: str
    text: str
    createdAt: str
    situation: str | None = None


class CreateGameResponse(BaseModel):
    state: GameState
    messages: list[ChatMessage]


class TurnRequest(BaseModel):
    index: int


class TurnResponse(BaseModel):
    state: GameState
    events: list[ChatMessage]


class ChatRequest(BaseModel):
    text: str


class ChatResponse(BaseModel):
    events: list[ChatMessage]


class GameListItem(BaseModel):
    gameId: str
    createdAt: str
    status: str
    winner: str | None = None


class GameListResponse(BaseModel):
    games: list[GameListItem]

