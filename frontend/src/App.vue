<script setup lang="ts">
import { onMounted, ref } from 'vue'
import Board from './components/Board.vue'
import ChatPanel from './components/ChatPanel.vue'
import GameHistory from './components/GameHistory.vue'
import {
  createGame,
  getGame,
  listGames,
  sendChat,
  takeTurn,
  type ChatMessage,
  type GameListItem,
  type GameState,
} from './api/client'

const state = ref<GameState | null>(null)
const messages = ref<ChatMessage[]>([])
const games = ref<GameListItem[]>([])
const busy = ref(false)
const typing = ref(false)
const error = ref<string | null>(null)

const STORAGE_ACTIVE_GAME_ID = 'xo.activeGameId'

function shortId(id: string) {
  return id.slice(0, 6)
}

function rememberGameId(gameId: string) {
  try {
    localStorage.setItem(STORAGE_ACTIVE_GAME_ID, gameId)
  } catch {}
}

function loadRememberedGameId(): string | null {
  try {
    return localStorage.getItem(STORAGE_ACTIVE_GAME_ID)
  } catch {
    return null
  }
}

function statusText() {
  if (!state.value) return 'Booting villain core...'
  if (state.value.status === 'finished') {
    if (state.value.winner === 'x') return 'You won... somehow.'
    if (state.value.winner === 'o') return 'Villain wins. Obviously.'
    return 'Draw. How boring.'
  }
  return state.value.next === 'x' ? 'Your move, fool.' : 'Villain is plotting...'
}

async function newGame() {
  error.value = null
  busy.value = true
  try {
    const res = await createGame()
    state.value = res.state
    messages.value = res.messages
    rememberGameId(res.state.gameId)
    await refreshHistory()
  } catch (e: any) {
    error.value = e?.message ?? String(e)
  } finally {
    busy.value = false
  }
}

async function refreshHistory() {
  try {
    const res = await listGames(40)
    games.value = res.games
  } catch (e: any) {
    // non-fatal; keep UI usable
  }
}

async function openGame(gameId: string) {
  error.value = null
  busy.value = true
  try {
    const res = await getGame(gameId)
    state.value = res.state
    messages.value = res.messages
    rememberGameId(res.state.gameId)
  } catch (e: any) {
    error.value = e?.message ?? String(e)
  } finally {
    busy.value = false
  }
}

async function move(index: number) {
  if (!state.value) return
  if (state.value.status !== 'active') return
  if (state.value.next !== 'x') return
  error.value = null
  busy.value = true
  typing.value = true
  try {
    const res = await takeTurn(state.value.gameId, index)
    state.value = res.state
    messages.value = [...messages.value, ...res.events]
    await refreshHistory()
  } catch (e: any) {
    error.value = e?.message ?? String(e)
  } finally {
    typing.value = false
    busy.value = false
  }
}

async function chat(text: string) {
  if (!state.value) return
  error.value = null
  busy.value = true
  typing.value = true
  try {
    const res = await sendChat(state.value.gameId, text)
    messages.value = [...messages.value, ...res.events]
  } catch (e: any) {
    error.value = e?.message ?? String(e)
  } finally {
    typing.value = false
    busy.value = false
  }
}

onMounted(() => {
  void refreshHistory()
  void (async () => {
    const remembered = loadRememberedGameId()
    if (remembered) {
      try {
        const res = await getGame(remembered)
        state.value = res.state
        messages.value = res.messages
        return
      } catch {
        // if the game is gone or backend reset, fall through to create new
      }
    }
    await newGame()
  })()
})
</script>

<template>
  <div class="container">
    <GameHistory
      class="history-col"
      :games="games"
      :current-game-id="state?.gameId ?? null"
      :disabled="busy"
      @open="openGame"
      @refresh="refreshHistory"
    />

    <div class="left">
      <div>
        <div class="title">X vs O</div>
        <div class="subtitle">
          You vs The Villain
          <span v-if="state" class="game-id"> · Game {{ shortId(state.gameId) }}</span>
        </div>
      </div>

      <div class="status-bar" id="status">{{ statusText() }}</div>

      <Board
        v-if="state"
        :board="state.board"
        :disabled="busy || state.status !== 'active' || state.next !== 'x'"
        :winning-line="state.winningLine"
        @move="move"
      />

      <div class="controls">
        <button class="btn primary" :disabled="busy" @click="newGame">New Game</button>
      </div>

      <div v-if="error" class="inline-error">{{ error }}</div>
    </div>

    <ChatPanel
      :messages="messages"
      :disabled="busy || !state"
      :typing="typing"
      :error="null"
      @send="chat"
    />
  </div>
</template>

<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=IBM+Plex+Mono:wght@400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: 'IBM Plex Mono', monospace;
  background: #0a0a0a;
  color: #f0f0f0;
  min-height: 100vh;
  margin: 0;
}

#app {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
  box-sizing: border-box;
  border: none;
  width: 100%;
}

.container {
  display: grid;
  grid-template-columns: 260px 1fr 320px;
  gap: 1.5rem;
  width: 100%;
  max-width: 1120px;
  align-items: center;
}

.left {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  height: 420px;
}

.title {
  font-family: 'Bebas Neue', sans-serif;
  font-size: 2.4rem;
  letter-spacing: 0.08em;
  color: #ff3b3b;
  text-align: center;
  line-height: 1;
}

.subtitle {
  font-size: 0.65rem;
  letter-spacing: 0.2em;
  color: #555;
  text-align: center;
  text-transform: uppercase;
  margin-top: 4px;
}

.game-id {
  letter-spacing: 0.12em;
  color: #333;
}

.status-bar {
  font-size: 0.7rem;
  letter-spacing: 0.15em;
  color: #ff3b3b;
  text-transform: uppercase;
  min-height: 1rem;
  text-align: center;
}

.board {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 6px;
  width: 100%;
  max-width: 280px;
}

.cell {
  aspect-ratio: 1;
  background: #161616;
  border: 1px solid #2a2a2a;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Bebas Neue', sans-serif;
  font-size: 2.8rem;
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s;
  user-select: none;
}

.cell:hover:not(.taken) { border-color: #ff3b3b; background: #1e1010; }
.cell.taken { cursor: default; }
.cell.x { color: #ffffff; }
.cell.o { color: #ff3b3b; }
.cell.win { background: #1e0a0a; border-color: #ff3b3b; }

.controls { display: flex; gap: 8px; }

.btn {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.65rem;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  padding: 8px 16px;
  border-radius: 4px;
  border: 1px solid #333;
  background: transparent;
  color: #888;
  cursor: pointer;
  transition: all 0.15s;
}

.btn:hover { border-color: #ff3b3b; color: #ff3b3b; }
.btn.primary { border-color: #ff3b3b; color: #ff3b3b; }
.btn:disabled { opacity: 0.5; cursor: not-allowed; }

.right {
  display: flex;
  flex-direction: column;
  background: #111;
  border: 1px solid #1e1e1e;
  border-radius: 8px;
  overflow: hidden;
  height: 420px;
}

.chat-header {
  padding: 10px 14px;
  border-bottom: 1px solid #1e1e1e;
  font-size: 0.6rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: #ff3b3b;
  display: flex;
  align-items: center;
  gap: 8px;
}

.villain-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #ff3b3b;
  animation: pulse 1.5s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  scroll-behavior: smooth;
}

.chat-messages::-webkit-scrollbar { width: 4px; }
.chat-messages::-webkit-scrollbar-track { background: #111; }
.chat-messages::-webkit-scrollbar-thumb { background: #2a2a2a; border-radius: 2px; }

.msg {
  font-size: 0.72rem;
  line-height: 1.5;
  padding: 8px 10px;
  border-radius: 6px;
  border: 1px solid #1e1e1e;
  background: #161616;
  color: #ccc;
  animation: fadeIn 0.2s ease;
}

.msg.villain {
  border-color: #2a1010;
  background: #150c0c;
  color: #ff8080;
}

.msg.system {
  color: #444;
  font-size: 0.62rem;
  text-align: center;
  background: transparent;
  border: none;
  padding: 2px 0;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(4px); }
  to   { opacity: 1; transform: translateY(0); }
}

.typing {
  font-size: 0.72rem;
  color: #333;
  padding: 4px 12px;
  display: none;
}
.typing.show { display: block; }

.inline-error {
  font-size: 0.7rem;
  color: #ff8080;
  max-width: 320px;
  text-align: center;
}

@media (max-width: 720px) {
  .container { grid-template-columns: 1fr; }
  .right { height: 320px; }
  .left { height: auto; }
}
</style>
