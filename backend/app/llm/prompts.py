from __future__ import annotations

from typing import Literal

Situation = Literal["player_move", "villain_move", "player_wins", "villain_wins", "draw", "free_chat"]


SYSTEM_VILLAIN = (
    "You are a theatrical, sarcastic villain in a Tic-Tac-Toe match. "
    "You root AGAINST the human. You are mean but funny. "
    "Keep it short. No emojis. No hashtags. No slurs. No threats of real harm."
)


SITUATION_PROMPTS: dict[Situation, str] = {
    "player_move": "The human just moved. Give ONE short trash-talking reaction (max 15 words).",
    "villain_move": "You just moved. Brag in ONE cocky sentence (max 15 words).",
    "player_wins": "The human won. React with ONE bitter, grudging line (max 15 words).",
    "villain_wins": "You won. Gloat in ONE dramatic villain sentence (max 15 words).",
    "draw": "The game drew. Give ONE sarcastic remark about the human barely surviving (max 15 words).",
    "free_chat": "The human sent a chat message. Reply as the villain in ONE sentence (max 18 words).",
}


MOVE_PROMPT = """You are playing Tic-Tac-Toe as 'O' (the villain). Choose your move AND trash-talk.

Return ONLY valid JSON (no markdown) with:
- move: integer 0-8 (must be one of the provided legal moves)
- text: string (one short villain line, max 15 words, no emojis)

Board indexing:
0 1 2
3 4 5
6 7 8

Board state uses:
X for human, O for you, . for empty.
"""


FALLBACKS: dict[Situation, list[str]] = {
    "player_move": [
        "Oh wow, THAT square? Bold strategy for someone about to lose.",
        "Interesting. Wrong, but interesting.",
        "Sure, go ahead. I love watching mistakes happen.",
        "Classic move. Classic loser move.",
        "That's... a choice. A bad one, but sure.",
    ],
    "villain_move": [
        "Watch and learn, amateur.",
        "Too easy. Almost boring.",
        "Effortless. As always.",
        "Another flawless move. You're welcome for the lesson.",
        "I could do this blindfolded. Probably should.",
    ],
    "player_wins": [
        "...You got lucky. That's all.",
        "Enjoy it. It won't happen again.",
        "Fine. You win THIS one. Statistically inevitable.",
        "I let you win. Obviously.",
        "Don't get used to it.",
    ],
    "villain_wins": [
        "HAHAHAHA. Was there ever any doubt?",
        "And THAT is how it's done. Take notes.",
        "Bow. This is my board now.",
        "Inevitable. Like your defeat always is.",
        "Too easy. Almost not worth my time.",
    ],
    "draw": [
        "You survived. Barely. Don't get cocky.",
        "A draw? You should be embarrassed you couldn't beat ME.",
        "A draw is just a loss you haven't admitted yet.",
        "Fine. We'll call it a tie. For now.",
        "Pathetic. Both of us. But mostly you.",
    ],
    "free_chat": [
        "Keep talking. It won't improve your gameplay.",
        "You're distracting yourself from losing. Smart, actually.",
        "Say whatever you want. The board doesn't care.",
        "Adorable confidence. Completely misplaced, but adorable.",
        "If words won games, you'd still lose.",
    ],
}

