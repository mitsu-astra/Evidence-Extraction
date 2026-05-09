import * as React from "react"
import { useAuth } from "@/lib/auth-context"
import {
  User,
  Mail,
  Shield,
  ChevronDown,
  Fingerprint,
  Cpu,
  Lock,
  Building2,
} from "lucide-react"
import { AnimatePresence, motion } from "framer-motion"

interface KmitSignupFormProps {
  onComplete?: () => void
  onLoginClick?: () => void
  onBackClick?: () => void
}

export default function KmitSignupForm({ onComplete, onLoginClick, onBackClick }: KmitSignupFormProps) {
  const { signIn } = useAuth()
  const [email, setEmail] = React.useState("")
  const [fullName, setFullName] = React.useState("")
  const [department, setDepartment] = React.useState("")
  const [loading, setLoading] = React.useState(false)
  const [error, setError] = React.useState<string | null>(null)
  const [success, setSuccess] = React.useState(false)
  const [credentials, setCredentials] = React.useState<{
    uid: string;
    email: string;
    password: string;
  } | null>(null)

  const handleSignup = async () => {
    if (!email) {
      setError("Email is required")
      return
    }

    if (!email.toLowerCase().endsWith('@kmit.edu.in')) {
      setError("Only @kmit.edu.in email addresses are allowed")
      return
    }

    setLoading(true)
    setError(null)

    try {
      // Register with KMIT backend
      const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001';
      const response = await fetch(`${apiBaseUrl}/api/auth/signup`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: email.toLowerCase(),
          full_name: fullName.trim() || null,
          department: department.trim() || null,
        }),
      })

      const data = await response.json()

      if (!data.success) {
        setError(data.error || "Signup failed")
        setLoading(false)
        return
      }

      // Success! Backend created user in forensic_users table
      setSuccess(true)
      setCredentials({
        uid: data.uid,
        email: data.email,
        password: data.password,
      })
      setError(null)
      
      // Auto-redirect after 10 seconds
      setTimeout(() => {
        handleProceed(data.uid, data.email, data.password)
      }, 10000)
    } catch (err) {
      setError("Failed to connect to server")
    }

    setLoading(false)
  }

  const handleProceed = async (uid?: string, email?: string, password?: string) => {
    const finalUid = uid || credentials?.uid
    const finalEmail = email || credentials?.email
    const finalPassword = password || credentials?.password
    
    if (finalUid && finalEmail && finalPassword) {
      // Sign in locally (backend already validated)
      await signIn(finalEmail, finalPassword)
      
      // Store KMIT info
      localStorage.setItem('kmit_uid', finalUid)
      localStorage.setItem('kmit_email', finalEmail)
      onComplete?.()
    }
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
              {success ? "Agent Enrolled" : "New Agent Enrollment"}
            </span>
          </div>
          <div className="flex items-center gap-2 px-3 py-1 bg-orange-500/10 border border-orange-500/30 rounded">
            <Shield size={12} className="text-orange-400" />
            <span className="text-[10px] font-mono font-bold text-orange-400 tracking-tighter uppercase whitespace-nowrap">
              Security Level: Restricted
            </span>
          </div>
        </div>

        <div className="p-8 space-y-8">
          <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.3 }}
            className="relative px-6 py-4 border border-blue-400/40 rounded bg-blue-500/5"
          >
            <div className="absolute -top-[1px] -left-[1px] w-4 h-4 border-t-2 border-l-2 border-blue-400" />
            <div className="absolute -bottom-[1px] -right-[1px] w-4 h-4 border-b-2 border-r-2 border-blue-400" />

            <div className="text-center space-y-1">
              <p className="text-xs font-mono font-medium text-blue-300 tracking-wide">
                KMIT Students / Faculty Only
              </p>
              <p className="text-[10px] font-mono text-blue-400/80">
                Use your official @kmit.edu.in email address
              </p>
            </div>
          </motion.div>

          <div className="text-center space-y-1">
            <h3 className="text-xs font-mono font-semibold text-white/40 tracking-[0.3em] uppercase">
              Forensic_Core V2.1
            </h3>
            <h2 className="text-3xl font-mono font-bold text-white tracking-tight text-glow-blue uppercase">
              {success ? "Account Created" : "New Agent Signup"}
            </h2>
          </div>

          {error && (
            <div className="px-4 py-3 rounded border border-red-500/40 bg-red-500/10 text-red-300 text-xs font-mono">
              {error}
            </div>
          )}

          {success && credentials ? (
            <div className="space-y-4">
              <div className="p-4 rounded border border-green-500/40 bg-green-500/10 text-xs font-mono text-green-200 space-y-2">
                <p className="font-semibold tracking-wide">SAVE THESE CREDENTIALS</p>
                <p>
                  UID: <span className="text-green-100">{credentials.uid}</span>
                </p>
                <p>
                  Email: <span className="text-green-100">{credentials.email}</span>
                </p>
                <p>
                  Password: <span className="text-green-100">{credentials.password}</span>
                </p>
              </div>
              <button
                type="button"
                className="w-full h-12 rounded bg-green-600 hover:bg-green-500 text-white font-mono font-bold tracking-wider uppercase transition-colors"
                onClick={() => handleProceed()}
              >
                Proceed to Analysis
              </button>
            </div>
          ) : (
            <form className="space-y-6" onSubmit={(e) => e.preventDefault()}>
              <div className="space-y-4">
                <div className="space-y-2">
                  <label className="text-[10px] font-mono font-bold text-white/50 tracking-widest uppercase flex items-center gap-2">
                    KMIT Email Address <span className="text-orange-500">*</span>
                  </label>
                  <div className="relative group">
                    <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-white/30 group-focus-within:text-blue-400 transition-colors">
                      <Mail size={18} />
                    </div>
                    <input
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="yourname@kmit.edu.in"
                      disabled={loading}
                      className="w-full bg-white/5 border border-white/10 rounded px-12 py-3.5 text-sm font-mono placeholder:text-white/20 focus:outline-none focus:border-blue-500/50 focus:bg-blue-500/5 transition-all text-white disabled:opacity-60"
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <label className="text-[10px] font-mono font-bold text-white/50 tracking-widest uppercase">
                    Full Name (Optional)
                  </label>
                  <div className="relative group">
                    <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-white/30 group-focus-within:text-blue-400 transition-colors">
                      <User size={18} />
                    </div>
                    <input
                      type="text"
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="John Doe"
                      disabled={loading}
                      className="w-full bg-white/5 border border-white/10 rounded px-12 py-3.5 text-sm font-mono placeholder:text-white/20 focus:outline-none focus:border-blue-500/50 focus:bg-blue-500/5 transition-all text-white disabled:opacity-60"
                    />
                  </div>
                </div>

                <div className="space-y-2">
                  <label className="text-[10px] font-mono font-bold text-white/50 tracking-widest uppercase">
                    Department (Optional)
                  </label>
                  <div className="relative group">
                    <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-white/30 group-focus-within:text-blue-400 transition-colors">
                      <Building2 size={18} />
                    </div>
                    <select
                      value={department}
                      onChange={(e) => setDepartment(e.target.value)}
                      disabled={loading}
                      className="w-full bg-white/5 border border-white/10 rounded pl-12 pr-10 py-3.5 text-sm font-mono appearance-none focus:outline-none focus:border-blue-500/50 focus:bg-blue-500/5 transition-all text-white/80 disabled:opacity-60"
                    >
                      <option value="" className="bg-[#0a0a0a]">
                        Select Department
                      </option>
                      <option value="cs" className="bg-[#0a0a0a]">
                        Computer Science
                      </option>
                      <option value="forensics" className="bg-[#0a0a0a]">
                        Digital Forensics
                      </option>
                      <option value="cyber" className="bg-[#0a0a0a]">
                        Cyber Security
                      </option>
                    </select>
                    <div className="absolute inset-y-0 right-0 pr-4 flex items-center pointer-events-none text-white/30 group-focus-within:text-blue-400 transition-colors">
                      <ChevronDown size={18} />
                    </div>
                  </div>
                </div>
              </div>

              <motion.button
                type="button"
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleSignup}
                disabled={loading}
                className="w-full group relative overflow-hidden rounded bg-orange-600 transition-all duration-300 glow-orange disabled:opacity-70"
              >
                <div className="absolute inset-0 bg-gradient-to-r from-orange-400 to-orange-600 opacity-80" />
                <div className="absolute inset-0 translate-x-[-100%] group-hover:translate-x-[100%] transition-transform duration-1000 bg-gradient-to-r from-transparent via-white/30 to-transparent skew-x-12" />
                <div className="absolute inset-0 bg-scanlines opacity-20 pointer-events-none" />

                <div className="relative h-14 flex items-center justify-center">
                  <span className="text-sm font-mono font-black text-white tracking-[0.25em] uppercase flex items-center gap-2">
                    {loading ? "Creating Account..." : "Create Account"}
                  </span>
                  <AnimatePresence>
                    {email && (
                      <motion.div
                        initial={{ scale: 0, opacity: 0 }}
                        animate={{ scale: 1, opacity: 1 }}
                        exit={{ scale: 0, opacity: 0 }}
                        className="absolute right-6"
                      >
                        <Lock size={16} className="text-white/80" />
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              </motion.button>

              <div className="pt-4 text-center">
                <button
                  type="button"
                  onClick={onLoginClick}
                  className="group text-[11px] font-mono font-bold tracking-widest text-white/40 hover:text-white transition-colors uppercase"
                >
                  Already have an account?{" "}
                  <span className="text-orange-500/80 group-hover:text-orange-400 transition-colors underline underline-offset-4 decoration-orange-500/30">
                    Login
                  </span>
                </button>
              </div>
            </form>
          )}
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
