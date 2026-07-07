import { create } from 'zustand'
import type { ChatResponse, Attraction, ItineraryPlan } from '@/services/api'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  plan?: ItineraryPlan
  recommendations?: Attraction[]
  sessionId?: string
}

interface ChatState {
  messages: Message[]
  sessionId: string | null
  isLoading: boolean
  addMessage: (msg: Omit<Message, 'id' | 'timestamp'>) => void
  setLoading: (loading: boolean) => void
  setSessionId: (id: string | null) => void
  clearChat: () => void
  getLastMessages: (n: number) => string[]
}

let messageCounter = 0

export const useChatStore = create<ChatState>()((set, get) => ({
  messages: [],
  sessionId: null,
  isLoading: false,

  addMessage: (msg) => {
    const id = `msg_${++messageCounter}_${Date.now()}`
    set((state) => ({
      messages: [
        ...state.messages,
        { ...msg, id, timestamp: new Date() },
      ],
    }))
  },

  setLoading: (loading) => set({ isLoading: loading }),

  setSessionId: (id) => set({ sessionId: id }),

  clearChat: () => {
    messageCounter = 0
    set({ messages: [], sessionId: null })
  },

  getLastMessages: (n) => {
    const msgs = get().messages.slice(-n)
    return msgs.map((m) => `${m.role === 'user' ? '用户' : '助手'}: ${m.content}`)
  },
}))
