<script setup lang="ts">
import type { Cell } from '../api/client'

const props = defineProps<{
  board: Cell[]
  disabled?: boolean
  winningLine?: number[] | null
}>()

const emit = defineEmits<{
  (e: 'move', index: number): void
}>()

function cls(i: number) {
  const v = props.board[i]
  const win = props.winningLine?.includes(i)
  return [
    'cell',
    v ? 'taken' : '',
    v === 'x' ? 'x' : '',
    v === 'o' ? 'o' : '',
    win ? 'win' : '',
  ]
    .filter(Boolean)
    .join(' ')
}
</script>

<template>
  <div class="board" role="grid" aria-label="Tic tac toe board">
    <button
      v-for="i in 9"
      :key="i - 1"
      class="cell-btn"
      :class="cls(i - 1)"
      :disabled="disabled || !!board[i - 1]"
      @click="emit('move', i - 1)"
      :aria-label="`Cell ${i}`"
    >
      {{ board[i - 1] ? board[i - 1]!.toUpperCase() : '' }}
    </button>
  </div>
</template>

<style scoped>
.cell-btn {
  appearance: none;
  border: 0;
  padding: 0;
  margin: 0;
  width: 100%;
  height: 100%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  user-select: none;
}
.cell-btn:disabled {
  cursor: default;
}
</style>

