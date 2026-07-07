import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useCallback, useEffect, useState } from 'react'
import { useUserStore } from './store/userStore'
import RegistrationPage from './pages/RegistrationPage'
import ChatPage from './pages/ChatPage'
import ItineraryPage from './pages/ItineraryPage'

function App() {
  const { profile, hasProfile } = useUserStore()
  const [checking, setChecking] = useState(true)

  useEffect(() => {
    // Check localStorage for existing session
    const userId = localStorage.getItem('travel_agent_user_id')
    if (userId) {
      useUserStore.getState().loadProfile(userId)
    }
    setChecking(false)
  }, [])

  if (checking) {
    return (
      <div style={{
        display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh'
      }}>
        <div className="loading">正在加载...</div>
      </div>
    )
  }

  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={hasProfile ? <Navigate to="/chat" replace /> : <Navigate to="/register" replace />}
        />
        <Route path="/register" element={<RegistrationPage />} />
        <Route path="/chat" element={<ChatPage />} />
        <Route path="/itinerary/:planId" element={<ItineraryPage />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
