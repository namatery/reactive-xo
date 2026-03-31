<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import type { ChatMessage } from '../api/client'

const props = defineProps<{
  messages: ChatMessage[]
  disabled?: boolean
  typing?: boolean
  error?: string | null
}>()

const emit = defineEmits<{
  (e: 'send', text: string): void
}>()

const input = ref('')
const chatEl = ref<HTMLDivElement | null>(null)
const canSend = computed(() => !props.disabled && input.value.trim().length > 0)

async function scrollToBottom() {
  await nextTick()
  if (!chatEl.value) return
  chatEl.value.scrollTop = chatEl.value.scrollHeight
}

watch(
  () => props.messages.length,
  () => {
    void scrollToBottom()
  },
)

function send() {
  const text = input.value.trim()
  if (!text) return
  emit('send', text)
  input.value = ''
}
</script>

<template>
  <div class="right">
    <div class="chat-header">
      <div class="villain-dot" />
      Villain Commentary
    </div>

    <div ref="chatEl" class="chat-messages" aria-live="polite">
      <div
        v-for="m in messages"
        :key="m.id"
        class="msg"
        :class="m.role === 'villain' ? 'villain' : m.role === 'system' ? 'system' : 'player'"
      >
        <template v-if="m.role === 'system'">
          {{ m.text }}
        </template>
        <template v-else>
          {{ m.text }}
        </template>
      </div>
    </div>

    <div class="typing" :class="{ show: !!typing }">villain is thinking...</div>

    <form class="chat-input" @submit.prevent="send">
      <input
        v-model="input"
        class="chat-text"
        :disabled="disabled"
        maxlength="300"
        placeholder="Say something dumb..."
        autocomplete="off"
      />
      <button class="btn primary" type="submit" :disabled="!canSend">Send</button>
    </form>

    <div v-if="error" class="chat-error">{{ error }}</div>
  </div>
</template>

<style scoped>
.chat-input {
  display: flex;
  gap: 8px;
  padding: 10px 12px;
  border-top: 1px solid #1e1e1e;
  background: #0f0f0f;
}
.chat-text {
  flex: 1;
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.72rem;
  color: #ddd;
  background: #141414;
  border: 1px solid #222;
  border-radius: 6px;
  padding: 8px 10px;
  outline: none;
}
.chat-text:focus {
  border-color: #ff3b3b;
}
.chat-error {
  padding: 8px 12px;
  font-size: 0.65rem;
  color: #ff8080;
  border-top: 1px solid #1e1e1e;
}
.player {
  border-color: #1e1e1e;
  background: #141414;
  color: #ddd;
}
</style>

