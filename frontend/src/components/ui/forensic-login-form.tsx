import * as React from "react"
import { useAuth } from "@/lib/auth-context"
import {
  Mail,
  Shield,
  ChevronDown,
  Fingerprint,
  Cpu,
  Lock,
  KeyRound,
  UserSearch,
} from "lucide-react"
import { AnimatePresence, motion } from "framer-motion"

interface KmitLoginFormProps {
  onLogin?: () => void
  onSignupClick?: () => void
  onBackClick?: () => void
}

export default function KmitLoginForm({ onLogin, onSignupClick, onBackClick }: KmitLoginFormProps) {
  const { signIn } = useAuth()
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
    <div className="signup-theme min-h-screen w-full flex items-center justify-center p-4 font-sans relative overflow-hidden">
      <button
        type="button"
        onClick={onBackClick}
        className="fixed top-6 left-6 z-20 flex items-center gap-2 px-4 py-2 bg-white/5 border border-white/15 text-white/60 hover:text-white hover:border-blue-400/40 rounded-lg text-sm font-mono font-semibold transition-all duration-200"
      >
        <svg xmlns="http://www.w3.org/2000/svg" className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M15 19l-7-7 7-7" />
        </svg>
        Back
      </button>

      <div className="absolute inset-0 z-0 pointer-events-none opacity-35">
        <div className="absolute top-1/4 left-1/4 transform -translate-x-1/2 -translate-y-1/2">
          <Fingerprint size={400} className="text-white/15" strokeWidth={0.5} />
        </div>
        <div className="absolute bottom-1/4 right-1/4 transform translate-x-1/2 translate-y-1/2">
          <Fingerprint size={350} className="text-white/15" strokeWidth={0.5} />
        </div>
        <div className="absolute inset-0 flex items-center justify-center">
          <Cpu size={800} className="text-white/10" strokeWidth={0.2} />
        </div>
      </div>

      <motion.div
        initial={{ opacity: 0, y: 20, scale: 0.95 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.6, ease: "easeOut" }}
        className="w-full max-w-[500px] bg-[#0a0a0a]/90 backdrop-blur-xl border border-blue-500/30 rounded-lg overflow-hidden glow-blue z-10"
      >
        <div className="flex items-center justify-between px-6 py-4 border-b border-blue-500/20 bg-blue-500/5">
          <div className="flex items-center gap-3">
            <div className="w-2 h-2 rounded-full bg-blue-400 animate-pulse" />
            <span className="text-sm font-mono font-medium tracking-[0.2em] text-blue-100 uppercase">
              Agent Access Login
            </span>
          </div>
          <div className="flex items-center gap-2 px-3 py-1 bg-orange-500/10 border border-orange-500/30 rounded">
            <Shield size={12} className="text-orange-400" />
            <span className="text-[10px] font-mono font-bold text-orange-400 tracking-tighter uppercase whitespace-nowrap">
              Security Level: Restricted
            </span>
          </div>
        </div>

        <div className="p-8 space-y-6">
          <div className="text-center space-y-1">
            <h3 className="text-xs font-mono font-semibold text-white/40 tracking-[0.3em] uppercase">
              Forensic_Core V2.1
            </h3>
            <h2 className="text-3xl font-mono font-bold text-white tracking-tight text-glow-blue uppercase">
              Agent Login
            </h2>
          </div>

          {error && (
            <div className="px-4 py-3 rounded border border-red-500/40 bg-red-500/10 text-red-300 text-xs font-mono">
              {error}
            </div>
          )}

          {passwordSent && (
            <div className="px-4 py-3 rounded border border-green-500/40 bg-green-500/10 text-green-200 text-xs font-mono">
              <strong>Password sent to your email.</strong> Check inbox/spam and enter it below.
            </div>
          )}

          <div className="space-y-4">
            <div className="space-y-2">
              <label className="text-[10px] font-mono font-bold text-white/50 tracking-widest uppercase">
                UID
              </label>
              <input
                id="uid"
                type="text"
                placeholder="FORN123456"
                value={uid}
                onChange={(e) => setUid(e.target.value.toUpperCase())}
                disabled={loggingIn}
                className="w-full bg-white/5 border border-white/10 rounded px-4 py-3 text-sm font-mono placeholder:text-white/20 focus:outline-none focus:border-blue-500/50 focus:bg-blue-500/5 transition-all text-white disabled:opacity-60"
              />
            </div>

            <div className="space-y-2">
              <label className="text-[10px] font-mono font-bold text-white/50 tracking-widest uppercase">
                Password
              </label>
              <div className="relative group">
                <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-white/30 group-focus-within:text-blue-400 transition-colors">
                  <Lock size={18} />
                </div>
                <input
                  id="password"
                  type="password"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleLogin()}
                  disabled={loggingIn}
                  className="w-full bg-white/5 border border-white/10 rounded pl-12 pr-4 py-3 text-sm font-mono placeholder:text-white/20 focus:outline-none focus:border-blue-500/50 focus:bg-blue-500/5 transition-all text-white disabled:opacity-60"
                />
              </div>
            </div>
          </div>

          <motion.button
            type="button"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={handleLogin}
            disabled={loggingIn || !uid || !password}
            className="w-full group relative overflow-hidden rounded bg-orange-600 transition-all duration-300 glow-orange disabled:opacity-70"
          >
            <div className="absolute inset-0 bg-gradient-to-r from-orange-400 to-orange-600 opacity-80" />
            <div className="absolute inset-0 translate-x-[-100%] group-hover:translate-x-[100%] transition-transform duration-1000 bg-gradient-to-r from-transparent via-white/30 to-transparent skew-x-12" />
            <div className="absolute inset-0 bg-scanlines opacity-20 pointer-events-none" />
            <div className="relative h-14 flex items-center justify-center">
              <span className="text-sm font-mono font-black text-white tracking-[0.25em] uppercase">
                {loggingIn ? "Signing In..." : "Login"}
              </span>
            </div>
          </motion.button>

          <div className="border-t border-white/10 pt-4 space-y-3">
            <p className="text-xs font-mono text-white/60">
              Forgot password? Request a one-time password mail for your UID.
            </p>
            <button
              type="button"
              onClick={handleRequestPassword}
              disabled={requestingPassword || !uid}
              className="w-full h-11 rounded border border-orange-500/40 bg-orange-500/10 text-orange-300 text-xs font-mono font-bold tracking-widest uppercase hover:bg-orange-500/15 transition-colors disabled:opacity-60"
            >
              {requestingPassword ? "Sending..." : "Request Password (Mail)"}
            </button>
          </div>

          <div className="rounded border border-blue-500/25 overflow-hidden">
            <button
              type="button"
              className="w-full flex items-center justify-between px-4 py-3 bg-blue-500/5 text-blue-300 text-xs font-mono font-bold tracking-widest uppercase"
              onClick={() => {
                setShowFindUid(!showFindUid)
                setFindUidMessage(null)
                setFindUidError(null)
              }}
            >
              <span className="inline-flex items-center gap-2">
                <UserSearch size={14} />
                Forgot Your UID?
              </span>
              <ChevronDown size={14} className={showFindUid ? "rotate-180 transition-transform" : "transition-transform"} />
            </button>

            <AnimatePresence>
              {showFindUid && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: "auto" }}
                  exit={{ opacity: 0, height: 0 }}
                  className="px-4 py-4 bg-blue-500/5 space-y-3"
                >
                  <p className="text-xs font-mono text-white/60">
                    Enter your registered `@kmit.edu.in` email to receive UID.
                  </p>
                  {findUidMessage && (
                    <div className="px-3 py-2 rounded border border-green-500/40 bg-green-500/10 text-green-300 text-xs font-mono">
                      {findUidMessage}
                    </div>
                  )}
                  {findUidError && (
                    <div className="px-3 py-2 rounded border border-red-500/40 bg-red-500/10 text-red-300 text-xs font-mono">
                      {findUidError}
                    </div>
                  )}
                  <div className="relative group">
                    <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-white/30 group-focus-within:text-blue-400 transition-colors">
                      <Mail size={16} />
                    </div>
                    <input
                      id="find-uid-email"
                      type="email"
                      placeholder="yourname@kmit.edu.in"
                      value={findUidEmail}
                      onChange={(e) => setFindUidEmail(e.target.value)}
                      onKeyDown={(e) => e.key === "Enter" && handleFindUid()}
                      disabled={findingUid}
                      className="w-full bg-white/5 border border-blue-500/30 rounded pl-11 pr-4 py-2.5 text-sm font-mono placeholder:text-white/20 focus:outline-none focus:border-blue-400/70 transition-all text-white disabled:opacity-60"
                    />
                  </div>
                  <button
                    type="button"
                    onClick={handleFindUid}
                    disabled={findingUid || !findUidEmail}
                    className="w-full h-10 rounded bg-blue-600/80 hover:bg-blue-500 text-white text-xs font-mono font-bold tracking-widest uppercase transition-colors disabled:opacity-60"
                  >
                    {findingUid ? "Sending..." : "Send UID to Email"}
                  </button>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          <div className="pt-2 text-center">
            <button
              type="button"
              onClick={onSignupClick}
              className="group text-[11px] font-mono font-bold tracking-widest text-white/40 hover:text-white transition-colors uppercase"
            >
              Don't have an account?{" "}
              <span className="text-orange-500/80 group-hover:text-orange-400 transition-colors underline underline-offset-4 decoration-orange-500/30">
                Sign Up
              </span>
            </button>
          </div>
        </div>
      </motion.div>

      <div className="absolute bottom-6 w-full px-6 flex justify-between items-end opacity-30 pointer-events-none z-0">
        <div className="font-mono text-[10px] space-y-1">
          <p>SYSTEM_STATUS: NOMINAL</p>
          <p>ENCRYPTION: AES_256_GCM</p>
          <p>LOCATION: KMIT_MAIN_CAMPUS</p>
        </div>
        <div className="font-mono text-[10px] text-right space-y-1">
          <p>FOR_OFFICIAL_USE_ONLY</p>
          <p>© 2024 FORENSIC_CORE_SYSTEMS</p>
        </div>
      </div>
    </div>
  )
}
