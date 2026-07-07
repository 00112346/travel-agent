import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// ── Chat API ──

export interface ChatRequest {
  message: string
  session_id?: string
  user_id?: string
}

export interface IntentResult {
  intent: string
  confidence: number
  entities: Record<string, unknown>
  clarification_questions?: string[]
}

export interface Attraction {
  id: string
  name: string
  category: string
  location: string
  price_range: number
  rating: number
  duration_hours: number
  tags: string[]
}

export interface ItineraryDay {
  day: number
  date?: string
  activities: Attraction[]
  transport_notes?: string
  estimated_cost?: number
}

export interface ItineraryPlan {
  plan_id: string
  destination: string
  duration_days: number
  days: ItineraryDay[]
  total_estimated_cost?: number
  tips: string[]
}

export interface ChatResponse {
  session_id: string
  intent: IntentResult | null
  stage: string
  message: string
  plan: ItineraryPlan | null
  recommendations: Attraction[] | null
}

export async function sendChat(request: ChatRequest): Promise<ChatResponse> {
  const response = await api.post('/chat', request)
  return response.data
}

// ── User API ──

export interface RegisterRequest {
  name: string
  email: string
  interests: string[]
  travel_styles: string[]
  budget_range?: {
    min_budget: number
    max_budget: number
    currency: string
  }
}

export async function registerUser(data: RegisterRequest): Promise<{
  user_id: string
  name: string
  interests: string[]
  travel_styles: string[]
  message: string
}> {
  const response = await api.post('/user/register', data)
  return response.data
}

export async function getUserProfile(userId: string): Promise<Record<string, unknown>> {
  const response = await api.get(`/user/${userId}/profile`)
  return response.data
}

export async function rateAttraction(
  userId: string,
  attractionId: string,
  score: number,
): Promise<{ status: string; message: string }> {
  const response = await api.post(`/user/${userId}/rate?attraction_id=${attractionId}&score=${score}`)
  return response.data
}

// ── Planning API ──

export async function getPlanningStatus(sessionId: string): Promise<{
  stage: string
  entities: Record<string, unknown>
  preferences: Record<string, unknown>
  message_count: number
}> {
  const response = await api.get(`/planning/${sessionId}/status`)
  return response.data
}
