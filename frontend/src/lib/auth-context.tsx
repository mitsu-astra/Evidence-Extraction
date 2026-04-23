/**
 * BACKEND AUTH CONTEXT
 * Authenticates against Flask backend (forensic_users table)
 */

import React, { createContext, useContext, useEffect, useState } from 'react'

interface User {
  email: string
  uid?: string
}

interface AuthContextType {
  user: User | null
  session: any
  loading: boolean
  signUp: (email: string, password: string) => Promise<{ error: Error | null }>
  signIn: (email: string, password: string) => Promise<{ error: Error | null }>
  signOut: () => Promise<void>
  resetPassword: (email: string) => Promise<{ error: Error | null }>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Check localStorage for existing session
    const savedEmail = localStorage.getItem('kmit_email')
    const savedUid = localStorage.getItem('kmit_uid')
    
    if (savedEmail && savedUid) {
      // Verify session is still valid with backend
      const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001';
      fetch(`${apiBaseUrl}/api/auth/me`, {
        credentials: 'include' // Send session cookies
      })
        .then(res => res.json())
        .then(data => {
          if (data.logged_in) {
            setUser({ email: savedEmail, uid: savedUid })
          } else {
            // Session expired, clear localStorage
            localStorage.removeItem('kmit_email')
            localStorage.removeItem('kmit_uid')
          }
        })
        .catch(() => {
          // Backend offline or error, clear session
          localStorage.removeItem('kmit_email')
          localStorage.removeItem('kmit_uid')
        })
        .finally(() => {
          setLoading(false)
        })
    } else {
      setLoading(false)
    }
  }, [])

  const signUp = async (email: string, password: string) => {
    // Backend handles signup via /api/auth/signup
    setUser({ email })
    return { error: null }
  }

  const signIn = async (email: string, password: string) => {
    // Backend validates via /api/auth/login
    const uid = localStorage.getItem('kmit_uid') || ''
    setUser({ email, uid })
    return { error: null }
  }

  const signOut = async () => {
    localStorage.removeItem('kmit_email')
    localStorage.removeItem('kmit_uid')
    setUser(null)
  }

  const resetPassword = async (email: string) => {
    return { error: new Error('Password reset handled by backend') }
  }

  const value = {
    user,
    session: null,
    loading,
    signUp,
    signIn,
    signOut,
    resetPassword,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
