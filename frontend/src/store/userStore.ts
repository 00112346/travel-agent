import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { getUserProfile } from '@/services/api'

interface UserProfile {
  user_id: string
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

interface UserState {
  profile: UserProfile | null
  userId: string | null
  hasProfile: boolean
  loading: boolean
  error: string | null
  setProfile: (profile: UserProfile) => void
  loadProfile: (userId: string) => Promise<void>
  clearProfile: () => void
}

export const useUserStore = create<UserState>()(
  persist(
    (set) => ({
      profile: null,
      userId: null,
      hasProfile: false,
      loading: false,
      error: null,

      setProfile: (profile) => set({
        profile,
        userId: profile.user_id,
        hasProfile: true,
      }),

      loadProfile: async (userId) => {
        set({ loading: true, error: null })
        try {
          const data = await getUserProfile(userId)
          set({
            profile: data as UserProfile,
            userId,
            hasProfile: true,
            loading: false,
          })
        } catch (err: unknown) {
          set({
            error: err instanceof Error ? err.message : '加载用户资料失败',
            loading: false,
          })
        }
      },

      clearProfile: () => set({
        profile: null,
        userId: null,
        hasProfile: false,
      }),
    }),
    {
      name: 'travel-agent-user',
      partialize: (state) => ({
        profile: state.profile,
        userId: state.userId,
        hasProfile: state.hasProfile,
      }),
    },
  ),
)
