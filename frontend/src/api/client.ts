export type Player = 'x' | 'o'
export type Cell = Player | null

export type GameState = {
  gameId: string
  board: Cell[]
  next: Player
  status: 'active' | 'finished'
  winner: Player | 'draw' | null
  winningLine: number[] | null
}

export type ChatMessage = {
  id: number
  role: 'player' | 'villain' | 'system'
  text: string
  createdAt: string
  situation?: string | null
}

const API_BASE = 'http://localhost:8000'

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const msg = typeof data?.detail === 'string' ? data.detail : 'Request failed'
    throw new Error(msg)
  }
  return data as T
}

export async function createGame(): Promise<{ state: GameState; messages: ChatMessage[] }> {
  return api('/api/games', { method: 'POST' })
}

export async function getGame(gameId: string): Promise<{ state: GameState; messages: ChatMessage[] }> {
  return api(`/api/games/${encodeURIComponent(gameId)}`)
}

export type GameListItem = {
  gameId: string
  createdAt: string
  status: 'active' | 'finished'
  winner: Player | 'draw' | null
}

export async function listGames(limit = 30): Promise<{ games: GameListItem[] }> {
  return api(`/api/games?limit=${encodeURIComponent(String(limit))}`)
}

export async function takeTurn(
  gameId: string,
  index: number,
): Promise<{ state: GameState; events: ChatMessage[] }> {
  return api(`/api/games/${encodeURIComponent(gameId)}/turn`, {
    method: 'POST',
    body: JSON.stringify({ index }),
  })
}

export async function sendChat(
  gameId: string,
  text: string,
): Promise<{ events: ChatMessage[] }> {
  return api(`/api/games/${encodeURIComponent(gameId)}/chat`, {
    method: 'POST',
    body: JSON.stringify({ text }),
  })
}

