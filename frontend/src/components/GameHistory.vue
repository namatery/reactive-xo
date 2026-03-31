<script setup lang="ts">
import type { GameListItem } from '../api/client'

const props = defineProps<{
  games: GameListItem[]
  currentGameId?: string | null
  disabled?: boolean
}>()

const emit = defineEmits<{
  (e: 'open', gameId: string): void
  (e: 'refresh'): void
}>()

function badge(g: GameListItem) {
  if (g.status === 'active') return 'ACTIVE'
  if (g.winner === 'x') return 'YOU'
  if (g.winner === 'o') return 'VILLAIN'
  if (g.winner === 'draw') return 'DRAW'
  return 'DONE'
}
</script>

<template>
  <aside class="history">
    <div class="history-header">
      <div class="history-title">History</div>
      <button class="btn" type="button" :disabled="disabled" @click="emit('refresh')">Refresh</button>
    </div>

    <div class="history-list" role="list">
      <button
        v-for="g in games"
        :key="g.gameId"
        class="history-item"
        :class="{ active: g.gameId === currentGameId }"
        type="button"
        :disabled="disabled"
        @click="emit('open', g.gameId)"
      >
        <div class="row">
          <div class="id">{{ g.gameId.slice(0, 6) }}</div>
          <div class="badge">{{ badge(g) }}</div>
        </div>
        <div class="meta">{{ new Date(g.createdAt).toLocaleString() }}</div>
      </button>
      <div v-if="games.length === 0" class="empty">No games yet. Start losing.</div>
    </div>
  </aside>
</template>

<style scoped>
.history {
  background: #111;
  border: 1px solid #1e1e1e;
  border-radius: 8px;
  overflow: hidden;
  height: 420px;
  display: flex;
  flex-direction: column;
}

.history-header {
  padding: 10px 12px;
  border-bottom: 1px solid #1e1e1e;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.history-title {
  font-size: 0.6rem;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: #ff3b3b;
}

.history-list {
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  overflow-y: auto;
}

.history-item {
  text-align: left;
  border: 1px solid #1e1e1e;
  background: #161616;
  border-radius: 8px;
  padding: 8px 10px;
  color: #ccc;
  cursor: pointer;
}

.history-item:hover {
  border-color: #ff3b3b;
}

.history-item.active {
  border-color: #ff3b3b;
  background: #150c0c;
}

.row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.id {
  font-size: 0.72rem;
  letter-spacing: 0.12em;
}

.badge {
  font-size: 0.58rem;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: #555;
  border: 1px solid #222;
  padding: 2px 6px;
  border-radius: 999px;
}

.history-item.active .badge {
  color: #ff8080;
  border-color: #2a1010;
}

.meta {
  margin-top: 4px;
  font-size: 0.6rem;
  color: #444;
}

.empty {
  font-size: 0.7rem;
  color: #444;
  padding: 8px 4px;
}
</style>

