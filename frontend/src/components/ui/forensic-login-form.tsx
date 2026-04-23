import * as React from "react"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { useAuth } from "@/lib/auth-context"
import { useNavigate } from "react-router-dom"

interface KmitLoginFormProps {
  onLogin?: () => void;
}

export default function KmitLoginForm({ onLogin }: KmitLoginFormProps) {
  const { signIn } = useAuth()
  const navigate = useNavigate()
  const [uid, setUid] = React.useState("")
  const [password, setPassword] = React.useState("")
  const [loggingIn, setLoggingIn] = React.useState(false)
  const [requestingPassword, setRequestingPassword] = React.useState(false)
  const [error, setError] = React.useState<string | null>(null)
  const [passwordSent, setPasswordSent] = React.useState(false)

  // "Find my UID" state
  const [showFindUid, setShowFindUid] = React.useState(false)
  const [findUidEmail, setFindUidEmail] = React.useState("")
  const [findingUid, setFindingUid] = React.useState(false)
  const [findUidMessage, setFindUidMessage] = React.useState<string | null>(null)
  const [findUidError, setFindUidError] = React.useState<string | null>(null)

  // Direct login with UID + password
  const handleLogin = async () => {
    if (!uid || !password) {
      setError("Please enter both UID and password")
      return
    }
    setLoggingIn(true)
    setError(null)
    try {
      const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001';
      const verifyResponse = await fetch(`${apiBaseUrl}/api/auth/verify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ uid: uid.toUpperCase(), password }),
      })
      const verifyData = await verifyResponse.json()
      if (!verifyData.valid) {
        setError("Invalid UID or password")
        setLoggingIn(false)
        return
      }
      const userResponse = await fetch(`${apiBaseUrl}/api/auth/user/${uid.toUpperCase()}`)
      const userData = await userResponse.json()
      if (!userData.success) {
        setError("Failed to fetch user data")
        setLoggingIn(false)
        return
      }
      await signIn(userData.email, password)
      await fetch(`${apiBaseUrl}/api/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ uid: uid.toUpperCase() }),
      })
      localStorage.setItem('kmit_uid', uid.toUpperCase())
      localStorage.setItem('kmit_email', userData.email)
      onLogin?.()
    } catch {
      setError('Login failed. Please check your connection.')
      setLoggingIn(false)
    }
  }

  // Request new password via email
  const handleRequestPassword = async () => {
    if (!uid) {
      setError("Please enter your UID first")
      return
    }
    setRequestingPassword(true)
    setError(null)
    setPasswordSent(false)
    try {
      const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001';
      const response = await fetch(`${apiBaseUrl}/api/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ uid: uid.toUpperCase() }),
      })
      const data = await response.json()
      if (data.success) {
        setPasswordSent(true)
        setError(null)
      } else {
        if (data.error && data.error.includes("already sent recently")) {
          setError("Mail already sent! Check your inbox. If not found, check spam folder.")
        } else {
          setError(data.error || "Failed to send password")
        }
        setPasswordSent(false)
      }
    } catch {
      setError("Failed to connect to server")
      setPasswordSent(false)
    }
    setRequestingPassword(false)
  }

  // Find UID by email
  const handleFindUid = async () => {
    if (!findUidEmail) {
      setFindUidError("Please enter your registered email address")
      return
    }
    setFindingUid(true)
    setFindUidError(null)
    setFindUidMessage(null)
    try {
      const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001';
      const response = await fetch(`${apiBaseUrl}/api/auth/find-uid`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: findUidEmail.toLowerCase() }),
      })
      const data = await response.json()
      if (data.success) {
        setFindUidMessage(data.message)
        setFindUidError(null)
      } else {
        setFindUidError(data.error || "Something went wrong. Please try again.")
      }
    } catch {
      setFindUidError("Failed to connect to server. Is the backend running?")
    }
    setFindingUid(false)
  }

  return (
    <div
      className="w-full max-w-md mx-auto border rounded-lg overflow-hidden p-8 flex flex-col gap-6"
      style={{
        background: 'rgba(10, 10, 10, 0.85)',
        border: '1px solid rgba(255, 255, 255, 0.08)',
        backdropFilter: 'blur(12px)',
        fontFamily: "'Courier Prime', monospace",
      }}
    >
      {/* Header */}
      <div className="text-center mb-2">
        <p className="text-xs tracking-[0.25em] uppercase mb-1" style={{ color: 'rgba(255,255,255,0.4)' }}>
          FORENSIC CORE v2.1
        </p>
        <h2 className="text-2xl font-bold tracking-widest uppercase" style={{ color: '#e0e0e0', fontFamily: "'Oswald', sans-serif" }}>
          LOGIN
        </h2>
      </div>

      <div className="flex flex-col gap-4">
        {/* Error */}
        {error && (
          <div className="p-3 rounded text-sm" style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.3)', color: '#ef4444' }}>
            {error}
          </div>
        )}

        {/* Password Sent Success */}
        {passwordSent && (
          <div className="p-3 rounded text-sm" style={{ background: 'rgba(34, 197, 94, 0.1)', border: '1px solid rgba(34, 197, 94, 0.3)', color: '#22c55e' }}>
            <strong>✓ Password sent to your email!</strong><br />
            <span style={{ fontSize: '0.75rem', opacity: 0.8 }}>Check your inbox and enter it below</span>
          </div>
        )}

        {/* UID Input */}
        <div>
          <Label htmlFor="uid" className="text-xs tracking-widest uppercase mb-2 block" style={{ color: 'rgba(255,255,255,0.6)' }}>
            UID
          </Label>
          <Input
            id="uid"
            type="text"
            placeholder="FORN123456"
            value={uid}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) => setUid(e.target.value.toUpperCase())}
            disabled={loggingIn}
            style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.12)', color: '#e0e0e0', borderRadius: '4px' }}
          />
        </div>

        {/* Password Input */}
        <div>
          <Label htmlFor="password" className="text-xs tracking-widest uppercase mb-2 block" style={{ color: 'rgba(255,255,255,0.6)' }}>
            PASSWORD
          </Label>
          <Input
            id="password"
            type="password"
            placeholder="Enter your password"
            value={password}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) => setPassword(e.target.value)}
            onKeyPress={(e: React.KeyboardEvent<HTMLInputElement>) => e.key === 'Enter' && handleLogin()}
            disabled={loggingIn}
            style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(255,255,255,0.12)', color: '#e0e0e0', borderRadius: '4px' }}
          />
        </div>

        {/* Login Button */}
        <button
          className="w-full py-2.5 rounded text-sm font-bold tracking-widest uppercase transition-all duration-200"
          onClick={handleLogin}
          disabled={loggingIn || !uid || !password}
          style={{
            background: (loggingIn || !uid || !password) ? '#1a7a3a' : '#22c55e',
            color: (loggingIn || !uid || !password) ? '#fff' : '#000',
            border: 'none',
            letterSpacing: '0.15em',
            opacity: (loggingIn || !uid || !password) ? 0.7 : 1,
            cursor: (loggingIn || !uid || !password) ? 'not-allowed' : 'pointer',
          }}
        >
          {loggingIn ? 'SIGNING IN...' : 'LOGIN'}
        </button>

        {/* Divider */}
        <div className="relative my-2">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t" style={{ borderColor: 'rgba(255,255,255,0.1)' }}></div>
          </div>
          <div className="relative flex justify-center text-xs uppercase">
            <span className="px-2" style={{ background: 'rgba(10, 10, 10, 0.85)', color: 'rgba(255,255,255,0.4)' }}>OR</span>
          </div>
        </div>

        {/* Request New Password Section */}
        <div className="p-4 rounded" style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.08)' }}>
          <p className="text-xs mb-3" style={{ color: 'rgba(255,255,255,0.6)' }}>
            <strong>Forgot your password?</strong><br />
            We'll send a generated password to your registered email.
          </p>
          <button
            className="w-full py-2 rounded text-xs font-bold tracking-widest uppercase transition-all duration-200"
            onClick={handleRequestPassword}
            disabled={requestingPassword || !uid}
            style={{
              background: (requestingPassword || !uid) ? '#6b2509' : '#b7410e',
              color: '#fff',
              border: 'none',
              letterSpacing: '0.15em',
              opacity: (requestingPassword || !uid) ? 0.7 : 1,
              cursor: (requestingPassword || !uid) ? 'not-allowed' : 'pointer',
            }}
          >
            {requestingPassword ? 'SENDING...' : 'REQUEST PASSWORD (SENT TO MAIL)'}
          </button>
        </div>

        {/* ── Find My UID Section ───────────────────────────── */}
        <div className="rounded overflow-hidden" style={{ border: '1px solid rgba(96,165,250,0.2)' }}>
          <button
            className="w-full flex items-center justify-between px-4 py-3 text-xs font-bold tracking-widest uppercase transition-all duration-200"
            onClick={() => { setShowFindUid(!showFindUid); setFindUidMessage(null); setFindUidError(null) }}
            style={{
              background: showFindUid ? 'rgba(96,165,250,0.1)' : 'rgba(255,255,255,0.02)',
              color: '#60a5fa',
              border: 'none',
              cursor: 'pointer',
              letterSpacing: '0.12em',
              fontFamily: 'inherit',
            }}
          >
            <span>🔍 Forgot your UID?</span>
            <span style={{ fontSize: '0.9rem', transition: 'transform 0.2s', transform: showFindUid ? 'rotate(180deg)' : 'rotate(0deg)', display: 'inline-block' }}>▼</span>
          </button>

          {showFindUid && (
            <div className="px-4 pb-4 pt-2 flex flex-col gap-3" style={{ background: 'rgba(96,165,250,0.04)' }}>
              <p className="text-xs" style={{ color: 'rgba(255,255,255,0.5)' }}>
                Enter your registered <strong style={{ color: 'rgba(255,255,255,0.7)' }}>@kmit.edu.in</strong> email. We'll send your UID to your inbox.
              </p>

              {findUidMessage && (
                <div className="p-2 rounded text-xs" style={{ background: 'rgba(34,197,94,0.1)', border: '1px solid rgba(34,197,94,0.3)', color: '#22c55e' }}>
                  ✓ {findUidMessage}
                </div>
              )}
              {findUidError && (
                <div className="p-2 rounded text-xs" style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.3)', color: '#ef4444' }}>
                  {findUidError}
                </div>
              )}

              <Input
                id="find-uid-email"
                type="email"
                placeholder="yourname@kmit.edu.in"
                value={findUidEmail}
                onChange={(e: React.ChangeEvent<HTMLInputElement>) => setFindUidEmail(e.target.value)}
                onKeyPress={(e: React.KeyboardEvent<HTMLInputElement>) => e.key === 'Enter' && handleFindUid()}
                disabled={findingUid}
                style={{ background: 'rgba(255,255,255,0.04)', border: '1px solid rgba(96,165,250,0.25)', color: '#e0e0e0', borderRadius: '4px', fontSize: '0.8rem' }}
              />

              <button
                className="w-full py-2 rounded text-xs font-bold tracking-widest uppercase transition-all duration-200"
                onClick={handleFindUid}
                disabled={findingUid || !findUidEmail}
                style={{
                  background: (findingUid || !findUidEmail) ? '#1e3a5f' : '#2563eb',
                  color: '#fff',
                  border: 'none',
                  letterSpacing: '0.12em',
                  opacity: (findingUid || !findUidEmail) ? 0.7 : 1,
                  cursor: (findingUid || !findUidEmail) ? 'not-allowed' : 'pointer',
                  fontFamily: 'inherit',
                }}
              >
                {findingUid ? 'SENDING...' : 'SEND MY UID TO EMAIL'}
              </button>
            </div>
          )}
        </div>
        {/* ─────────────────────────────────────────────────── */}

        {/* Signup Link */}
        <div className="text-center pt-4 border-t" style={{ borderColor: 'rgba(255,255,255,0.1)' }}>
          <p className="text-xs" style={{ color: 'rgba(255,255,255,0.5)' }}>
            DON'T HAVE AN ACCOUNT?{' '}
            <button onClick={() => navigate('/signup')} className="font-bold hover:underline" style={{ color: '#60a5fa' }}>
              SIGN UP
            </button>
          </p>
        </div>
      </div>
    </div>
  )
}
