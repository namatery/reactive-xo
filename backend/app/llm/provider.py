from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass

import httpx

from app.llm.prompts import FALLBACKS, MOVE_PROMPT, SYSTEM_VILLAIN, SITUATION_PROMPTS, Situation
from app.settings import settings


@dataclass(frozen=True)
class MoveReply:
    move: int
    text: str


class VillainLLM:
    def __init__(self) -> None:
        self._api_key = settings.openrouter_api_key
        self._model = settings.openrouter_model
        self._site_url = settings.openrouter_site_url
        self._app_name = settings.openrouter_app_name

    def enabled(self) -> bool:
        return bool(self._api_key)

    def fallback(self, situation: Situation) -> str:
        options = FALLBACKS.get(situation, FALLBACKS["player_move"])
        return random.choice(options)

    async def _chat(self, *, system: str, user: str, max_tokens: int = 120) -> str | None:
        if not self._api_key:
            return None
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        # Optional OpenRouter metadata headers
        if self._site_url:
            headers["HTTP-Referer"] = self._site_url
        if self._app_name:
            headers["X-Title"] = self._app_name

        try:
            async with httpx.AsyncClient(timeout=18.0) as client:
                res = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers=headers,
                    json={
                        "model": self._model,
                        "max_tokens": max_tokens,
                        "messages": [
                            {"role": "system", "content": system},
                            {"role": "user", "content": user},
                        ],
                    },
                )
                data = res.json()
                content = (((data.get("choices") or [{}])[0]).get("message") or {}).get("content")
                if isinstance(content, str) and content.strip():
                    return content.strip()
        except Exception:
            return None
        return None

    async def comment(self, situation: Situation, *, user_text: str | None = None) -> str:
        prompt = SITUATION_PROMPTS[situation]
        if situation == "free_chat" and user_text:
            prompt = f'{prompt}\nHuman said: "{user_text}"'

        content = await self._chat(system=SYSTEM_VILLAIN, user=prompt, max_tokens=80)
        if content:
            return content
        return self.fallback(situation)

    async def choose_move(self, *, board_compact: str, legal_moves: list[int]) -> MoveReply | None:
        if not self._api_key:
            return None

        user = (
            f"{MOVE_PROMPT}\n"
            f"Legal moves: {legal_moves}\n"
            f"Board: {board_compact}\n"
        )
        content = await self._chat(system=SYSTEM_VILLAIN, user=user, max_tokens=120)
        if not content:
            return None

        # Try strict JSON parse, or extract the first JSON object.
        raw = content
        try:
            obj = json.loads(raw)
        except Exception:
            m = re.search(r"\{[\s\S]*\}", raw)
            if not m:
                return None
            try:
                obj = json.loads(m.group(0))
            except Exception:
                return None

        move = obj.get("move")
        text = obj.get("text")
        if not isinstance(move, int) or move not in legal_moves:
            return None
        if not isinstance(text, str) or not text.strip():
            text = self.fallback("villain_move")
        # Trim overly long text defensively
        text = " ".join(text.strip().split())
        if len(text) > 180:
            text = text[:180].rstrip()
        return MoveReply(move=move, text=text)


villain_llm = VillainLLM()

