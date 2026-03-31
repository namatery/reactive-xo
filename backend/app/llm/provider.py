from __future__ import annotations

import random

import httpx

from app.llm.prompts import FALLBACKS, SYSTEM_VILLAIN, SITUATION_PROMPTS, Situation
from app.settings import settings


class VillainLLM:
    def __init__(self) -> None:
        self._api_key = settings.anthropic_api_key
        self._model = settings.anthropic_model

    def enabled(self) -> bool:
        return bool(self._api_key)

    def fallback(self, situation: Situation) -> str:
        options = FALLBACKS.get(situation, FALLBACKS["player_move"])
        return random.choice(options)

    async def comment(self, situation: Situation, *, user_text: str | None = None) -> str:
        if not self._api_key:
            return self.fallback(situation)

        prompt = SITUATION_PROMPTS[situation]
        if situation == "free_chat" and user_text:
            prompt = f'{prompt}\nHuman said: "{user_text}"'

        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                res = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "Content-Type": "application/json",
                        "x-api-key": self._api_key,
                        "anthropic-version": "2023-06-01",
                    },
                    json={
                        "model": self._model,
                        "max_tokens": 80,
                        "system": SYSTEM_VILLAIN,
                        "messages": [{"role": "user", "content": prompt}],
                    },
                )
                data = res.json()
                text = (data.get("content") or [{}])[0].get("text")
                if isinstance(text, str) and text.strip():
                    return text.strip()
        except Exception:
            pass

        return self.fallback(situation)


villain_llm = VillainLLM()

