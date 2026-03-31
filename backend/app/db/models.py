from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


def _utcnow() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


class Game(Base):
    __tablename__ = "games"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )

    # 9-char board string, e.g. "x..o..x.." where '.' is empty
    board: Mapped[str] = mapped_column(String(9), default=".........", nullable=False)
    next_player: Mapped[str] = mapped_column(String(1), default="x", nullable=False)  # 'x' or 'o'
    status: Mapped[str] = mapped_column(String(16), default="active", nullable=False)  # active|finished
    winner: Mapped[str | None] = mapped_column(String(5), default=None)  # 'x'|'o'|'draw'|None

    moves: Mapped[list["Move"]] = relationship(back_populates="game", cascade="all, delete-orphan")
    messages: Mapped[list["Message"]] = relationship(back_populates="game", cascade="all, delete-orphan")


class Move(Base):
    __tablename__ = "moves"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_id: Mapped[str] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    player: Mapped[str] = mapped_column(String(1), nullable=False)  # 'x' or 'o'
    cell_index: Mapped[int] = mapped_column(Integer, nullable=False)  # 0..8

    game: Mapped[Game] = relationship(back_populates="moves")

    __table_args__ = (Index("ix_moves_game_created", "game_id", "created_at"),)


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    game_id: Mapped[str] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    role: Mapped[str] = mapped_column(String(10), nullable=False)  # 'player'|'villain'|'system'
    situation: Mapped[str | None] = mapped_column(String(32), default=None)
    text: Mapped[str] = mapped_column(Text, nullable=False)

    game: Mapped[Game] = relationship(back_populates="messages")

    __table_args__ = (Index("ix_messages_game_created", "game_id", "created_at"),)

