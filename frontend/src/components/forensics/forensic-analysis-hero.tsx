import React, { useEffect, useRef, useState } from 'react';
import { motion, useInView, useReducedMotion } from 'framer-motion';
import {
  Smartphone,
  Database,
  FileText,
  Monitor,
  Cloud,
  Lock,
  FileWarning,
  Building2,
  Scale,
  UploadCloud,
  Shield,
  BadgeCheck,
  HardDrive,
  Crosshair,
  GitBranch,
  FileCheck,
  Terminal
} from 'lucide-react';

const WORKFLOW_STEPS = [
  {
    icon: HardDrive,
    t: 'COLLECT',
    d: 'Bit-stream imaging & cloud snapshots. Maintain absolute data integrity from minute one.'
  },
  {
    icon: Crosshair,
    t: 'ANALYZE',
    d: 'Automated triage. Let AI surface high-value artifact clusters and hidden patterns instantly.'
  },
  {
    icon: GitBranch,
    t: 'EXTRACT',
    d: 'Stream validated evidence. Pull targeted carving paths without altering underlying metadata.'
  },
  {
    icon: FileCheck,
    t: 'REPORT',
    d: 'Court-admissible exports. Generate defensible reporting with automated cryptographic hashing.'
  }
] as const;

const CAPABILITY_CARDS = [
  {
    icon: Smartphone,
    t: 'Mobile Forensics',
    d: 'Bypass hardware locks and extract SQLite databases from iOS & Android.'
  },
  {
    icon: Monitor,
    t: 'Computer Analysis',
    d: 'Parse NTFS, APFS, and ext4 volumes with partition-aware filesystem recovery.'
  },
  {
    icon: Cloud,
    t: 'Cloud Extraction',
    d: 'Ingest cloud snapshots and mailbox exports while preserving acquisition metadata.'
  },
  {
    icon: Lock,
    t: 'Encrypted Recovery',
    d: 'GPU-accelerated brute-forcing and known-key decryption pipelines.'
  },
  {
    icon: Database,
    t: 'Timeline Reconstruction',
    d: 'Correlate file system, registry, and artifact timestamps into unified event lines.'
  },
  {
    icon: FileText,
    t: 'Report Generation',
    d: 'Export investigator-grade PDF and DOCX reports with hash-verified evidence tables.'
  }
] as const;

const DEMO_LOG_LINES = [
  { label: 'Messages database parsed', doneAt: 28 },
  { label: 'Deleted media index recovered', doneAt: 52 },
  { label: 'Location timeline reconstructed', doneAt: 76 },
  { label: 'Suspicious keyword clusters detected', doneAt: 94, alert: true }
] as const;

/**
 * Forensic Analysis Hero Component
 * Modern 3D parallax landing page with forensic investigation theme
 * Features: 3D perspective, mouse parallax tracking, grain effect
 */
interface ForensicAnalysisHeroProps {
  onBeginAnalysis?: () => void;
  onSignUp?: () => void;
}

function CountUp({ value, suffix = '', start }: { value: number; suffix?: string; start: boolean }) {
  const [count, setCount] = useState(0);
  const reduce = useReducedMotion();

  useEffect(() => {
    if (!start) return;
    if (reduce) {
      setCount(value);
      return;
    }
    const duration = 2000;
    const begin = performance.now();
    let raf = 0;
    const tick = (now: number) => {
      const p = Math.min((now - begin) / duration, 1);
      setCount(value * p);
      if (p < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [start, value, reduce]);

  return <>{Number.isInteger(value) ? Math.round(count).toLocaleString() : count.toFixed(1)}{suffix}</>;
}

function StorySections({ onBeginAnalysis, onSignUp }: { onBeginAnalysis?: () => void; onSignUp?: () => void }) {
  const reduce = useReducedMotion();
  const statsRef = useRef<HTMLDivElement>(null);
  const statsInView = useInView(statsRef, { once: true, amount: 0.3 });
  const [uploadProgress, setUploadProgress] = useState(0);
  const [scanProgress, setScanProgress] = useState(0);

  useEffect(() => {
    if (reduce) return;
    let raf = 0;
    const start = performance.now();
    const run = (t: number) => {
      const p = Math.min((t - start) / 4000, 1);
      const up = Math.min(p * 1.7, 1);
      const sc = p > 0.35 ? Math.min((p - 0.35) / 0.55, 1) : 0;
      setUploadProgress(Math.round(up * 100));
      setScanProgress(Math.round(sc * 100));
      if (p < 1) raf = requestAnimationFrame(run);
    };
    raf = requestAnimationFrame(run);
    return () => cancelAnimationFrame(raf);
  }, [reduce]);

  const sectionBg = {
    background:
      'radial-gradient(circle at 50% 38%, rgba(80,80,80,0.1), transparent 42%), repeating-radial-gradient(circle at 50% 58%, transparent 0, transparent 36px, rgba(255,255,255,0.04) 37px, transparent 38px), #0a0a0a'
  } as const;

  return (
    <div style={sectionBg} className="text-[#e0e0e0]">
      <section id="workflow" className="min-h-screen px-6 md:px-10 py-24 flex items-center justify-center border-t border-white/5">
        <motion.div
          initial={{ opacity: 0, y: 32 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.35 }}
          transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1] }}
          className="max-w-6xl w-full text-center"
        >
          <h2 className="text-3xl md:text-5xl font-['Oswald'] mb-4">
            Digital Evidence is Everywhere. Finding It is the Challenge.
          </h2>
          <p className="text-gray-400 text-sm md:text-base mb-10 font-['Sora']">How It Works</p>
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true, amount: 0.25 }}
            transition={{ duration: 0.6, delay: 0.15 }}
            className="relative mt-4"
          >
            <div
              aria-hidden
              className="hidden md:block absolute top-7 left-[10%] right-[10%] h-px bg-gradient-to-r from-transparent via-red-500/60 to-transparent"
            />
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-10 md:gap-6">
            {WORKFLOW_STEPS.map((s, i) => (
              <motion.div
                key={s.t}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1], delay: i * 0.1 }}
                className="relative flex flex-col items-center text-center"
              >
                <motion.div
                  whileHover={{ scale: 1.05 }}
                  className="relative mb-4 flex h-14 w-14 items-center justify-center rounded-lg border border-red-500/50 bg-[#121214] shadow-[0_0_24px_rgba(255,60,0,0.12)]"
                >
                  <span className="absolute -top-2 -right-2 flex h-5 w-5 items-center justify-center rounded-full bg-red-700/90 text-[10px] font-mono font-bold text-white">
                    {i + 1}
                  </span>
                  <s.icon className="h-6 w-6 text-red-300" strokeWidth={1.5} />
                </motion.div>
                <h4 className="font-['Oswald'] text-lg mb-1">{s.t}</h4>
                <p className="text-xs text-gray-400 leading-relaxed px-1">{s.d}</p>
              </motion.div>
            ))}
            </div>
          </motion.div>
        </motion.div>
      </section>

      <section id="capabilities" className="min-h-screen px-6 md:px-10 py-24 border-t border-white/5">
        <h3 className="text-center text-3xl md:text-5xl font-['Oswald'] mb-14">Capabilities</h3>
        <div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {CAPABILITY_CARDS.map((f, i) => (
            <motion.div
              key={f.t}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, amount: 0.2 }}
              transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1], delay: i * 0.08 }}
              whileHover={{ y: -6 }}
              className="rounded-2xl border border-red-900/50 bg-black/40 p-6 backdrop-blur-sm"
            >
              <f.icon className="w-7 h-7 text-red-300 mb-3" />
              <h4 className="font-['Oswald'] text-2xl mb-2">{f.t}</h4>
              <p className="text-gray-300 text-sm">{f.d}</p>
            </motion.div>
          ))}
        </div>
      </section>

      <section id="demo" className="min-h-screen px-6 md:px-10 py-24 border-t border-white/5 flex items-center">
        <div className="max-w-5xl mx-auto w-full">
          <h3 className="text-3xl md:text-5xl font-['Oswald'] mb-6">Live Process Demo</h3>
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.3 }}
            transition={{ duration: 0.6 }}
            className="rounded-xl border border-emerald-900/40 bg-[#0a0f0d] shadow-[inset_0_1px_0_rgba(52,211,153,0.08),0_24px_48px_rgba(0,0,0,0.5)] overflow-hidden"
          >
            <div className="flex items-center gap-2 border-b border-emerald-900/30 bg-[#071210] px-4 py-2.5">
              <Terminal className="h-3.5 w-3.5 text-emerald-500/80" />
              <span className="font-mono text-[11px] text-emerald-600/90 tracking-wide">forensic@sandbox — analysis_session</span>
              <span className="ml-auto font-mono text-[10px] text-emerald-700/70">PID 4421</span>
            </div>
            <motion.div className="p-4 md:p-6 font-mono text-[13px] leading-relaxed text-emerald-400/95 space-y-4">
              <div>
                <div className="flex items-center justify-between text-emerald-500/80 text-xs mb-1.5">
                  <span className="inline-flex items-center gap-2">
                    <UploadCloud className="w-3.5 h-3.5" />
                    <span className="text-sky-400/90">$</span> ingest --image evidence.dd
                  </span>
                  <span className="text-sky-300/80">{uploadProgress}%</span>
                </div>
                <div className="h-1.5 rounded-sm bg-emerald-950/80 overflow-hidden border border-emerald-900/30">
                  <motion.div
                    className="h-full bg-gradient-to-r from-sky-600 to-emerald-400 transition-all duration-300"
                    style={{ width: `${uploadProgress}%` }}
                  />
                </div>
              </div>
              <p className="text-sky-300/90">
                <span className="text-emerald-600/70">$</span> scan --deep
                <span className="inline-block w-2 animate-pulse">_</span>
                <span className="text-emerald-600/60 ml-2">{scanProgress}%</span>
              </p>
              <ul className="space-y-2.5 pl-1">
                {DEMO_LOG_LINES.map((line, i) => {
                  const complete = scanProgress >= line.doneAt;
                  const isAlert = 'alert' in line && line.alert;
                  return (
                    <motion.li
                      key={line.label}
                      initial={{ opacity: 0, x: 12 }}
                      whileInView={{ opacity: 1, x: 0 }}
                      viewport={{ once: true }}
                      transition={{ duration: 0.45, delay: 0.1 * i }}
                      className={`flex flex-col gap-1 rounded px-2 py-1.5 -mx-2 ${
                        isAlert ? 'text-amber-400/95' : complete ? 'text-emerald-300/90' : 'text-emerald-700/50'
                      }`}
                    >
                      <div className="flex items-start gap-2">
                        <span className={`shrink-0 text-xs ${complete ? 'text-emerald-400' : 'text-emerald-800'}`}>
                          {complete ? '[ ✓ ]' : '[ · ]'}
                        </span>
                        <span>{line.label}</span>
                      </div>
                      {complete && (
                        <div className="ml-6 h-0.5 w-full max-w-[180px] rounded-sm bg-emerald-950 overflow-hidden">
                          <motion.div
                            className={`h-full ${isAlert ? 'bg-amber-500/70' : 'bg-emerald-500/60'}`}
                            initial={{ width: 0 }}
                            animate={{ width: '100%' }}
                            transition={{ duration: 0.5, ease: 'easeOut' }}
                          />
                        </div>
                      )}
                    </motion.li>
                  );
                })}
              </ul>
              <p className="text-emerald-700/50 text-xs pt-1">
                <span className="text-emerald-600/70">$</span> awaiting operator...
              </p>
            </motion.div>
          </motion.div>
          <button type="button" className="mt-6 rounded-full bg-red-700/90 px-6 py-3 font-semibold text-sm hover:bg-red-600 transition-colors">
            Generate Report
          </button>
        </div>
      </section>
      <section ref={statsRef} id="metrics" className="min-h-screen px-6 md:px-10 py-24 border-t border-white/5 flex items-center">
        <div className="max-w-5xl mx-auto w-full rounded-2xl border border-white/[0.06] bg-[#121214] p-8 md:p-12">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 md:gap-8">
            {[
              { v: 10000000, s: '+', l: 'Evidence Files Analyzed', accent: 'text-[#ff3c00]' },
              { v: 99.7, s: '%', l: 'Recovery Rate', accent: 'text-amber-400' },
              { v: 500, s: '+', l: 'Law Enforcement Agencies', accent: 'text-[#ff3c00]' },
              { v: 2, s: 'min', l: 'Average Analysis Time', accent: 'text-amber-400' }
            ].map((x) => (
              <div key={x.l} className="rounded-xl border border-white/[0.04] bg-[#0a0a0a]/60 p-8 text-center">
                <p className={`text-4xl md:text-5xl font-['Oswald'] mb-2 ${x.accent}`}>
                  <CountUp value={x.v} suffix={x.s} start={statsInView} />
                </p>
                <p className="text-gray-400 text-sm">{x.l}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="min-h-screen px-6 md:px-10 py-24 border-t border-white/5 space-y-14">
        {[
          { icon: FileWarning, t: 'Criminal Investigation', d: 'Recover deleted messages, location history, call logs, and multimedia evidence from seized devices.' },
          { icon: Building2, t: 'Corporate Security', d: 'Investigate data breaches, insider threats, and policy violations with comprehensive device analysis.' },
          { icon: Scale, t: 'Legal Discovery', d: 'Support litigation with compliant evidence collection, chain of custody, and detailed forensic reports.' }
        ].map((u, i) => (
          <motion.div key={u.t} initial={{ opacity: 0, y: 24 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, amount: 0.2 }} transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1], delay: i * 0.1 }} className={`max-w-6xl mx-auto grid md:grid-cols-2 gap-8 items-center ${i % 2 ? 'md:[&>div:first-child]:order-2' : ''}`}>
            <div className="h-72 rounded-2xl border border-red-900/50 bg-black/40 flex items-center justify-center"><u.icon className="w-16 h-16 text-red-300" /></div>
            <div><h4 className="font-['Oswald'] text-3xl mb-3">{u.t}</h4><p className="text-gray-300">{u.d}</p></div>
          </motion.div>
        ))}
      </section>

      <section className="min-h-screen px-6 md:px-10 py-24 border-t border-white/5 flex items-center">
        <div className="max-w-5xl mx-auto w-full">
          <h3 className="text-center text-3xl md:text-5xl font-['Oswald'] mb-12">Technology & Security</h3>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-6">
            {[{ i: Shield, t: 'AES-256 Encrypted' }, { i: BadgeCheck, t: 'Chain of Custody' }, { i: FileText, t: 'Court-Admissible Reports' }, { i: Shield, t: 'GDPR Compliant' }, { i: BadgeCheck, t: 'SOC 2 Certified' }, { i: Database, t: 'Open Source Tools' }].map((b, i) => (
              <motion.div key={b.t} initial={{ opacity: 0, scale: 0.75 }} whileInView={{ opacity: 1, scale: 1 }} viewport={{ once: true, amount: 0.3 }} transition={{ duration: 0.65, ease: [0.22, 1, 0.36, 1], delay: i * 0.08 }} whileHover={{ rotate: 5, scale: 1.03 }} className="aspect-square rounded-full border border-red-800/60 bg-black/50 flex flex-col items-center justify-center text-center p-4">
                <b.i className="w-6 h-6 text-red-300 mb-2" />
                <span className="text-sm">{b.t}</span>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      <section className="min-h-screen px-6 md:px-10 py-24 border-t border-white/5 flex items-center justify-center bg-gradient-to-b from-transparent to-[#320b14]/80">
        <motion.div initial={{ opacity: 0, y: 24 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, amount: 0.4 }} transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1] }} className="text-center">
          <h3 className="font-['Oswald'] text-4xl md:text-6xl mb-7">Ready to Uncover the Truth?</h3>
          <div className="flex flex-wrap justify-center gap-4">
            <button onClick={onBeginAnalysis} className="rounded-full px-8 py-4 bg-[#7b0e18] text-white border border-red-400/40" type="button">LOGIN</button>
            <button onClick={onSignUp} className="rounded-full px-8 py-4 border border-white/35 text-white" type="button">SIGN UP</button>
          </div>
        </motion.div>
      </section>
    </div>
  );
}

const ForensicAnalysisHero: React.FC<ForensicAnalysisHeroProps> = ({ onBeginAnalysis, onSignUp }) => {
  const canvasRef = useRef<HTMLDivElement>(null);
  const layersRef = useRef<HTMLDivElement[]>([]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    // Mouse Parallax Logic
    const handleMouseMove = (e: MouseEvent) => {
      const x = (window.innerWidth / 2 - e.pageX) / 25;
      const y = (window.innerHeight / 2 - e.pageY) / 25;

      // Rotate the 3D Canvas
      canvas.style.transform = `rotateX(${55 + y / 2}deg) rotateZ(${-25 + x / 2}deg)`;

      // Apply depth shift to layers
      layersRef.current.forEach((layer, index) => {
        if (!layer) return;
        const depth = (index + 1) * 15;
        const moveX = x * (index + 1) * 0.2;
        const moveY = y * (index + 1) * 0.2;
        layer.style.transform = `translateZ(${depth}px) translate(${moveX}px, ${moveY}px)`;
      });
    };

    // Entrance Animation — use a single rAF so the browser flushes the
    // initial style before animating. Transition capped at 0.4s so content
    // is visible almost immediately instead of waiting 2.8s.
    canvas.style.opacity = '0';
    canvas.style.transform = 'rotateX(55deg) rotateZ(-25deg) scale(0.96)';
    canvas.style.transition = 'opacity 0.4s ease, transform 0.4s cubic-bezier(0.16, 1, 0.3, 1)';

    const frameId = requestAnimationFrame(() => {
      canvas.style.opacity = '1';
      canvas.style.transform = 'rotateX(55deg) rotateZ(-25deg) scale(1)';
    });

    window.addEventListener('mousemove', handleMouseMove);

    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      cancelAnimationFrame(frameId);
    };
  }, []);

  useEffect(() => {
    const html = document.documentElement;
    const prev = html.style.scrollBehavior;
    html.style.scrollBehavior = 'smooth';
    return () => {
      html.style.scrollBehavior = prev;
    };
  }, []);

  return (
    <>
      <style>{`
        :root {
          --bg: #0a0a0a;
          --silver: #e0e0e0;
          --accent: #ff3c00;
          --grain-opacity: 0.15;
        }

        .forensic-hero-body {
          background-color: var(--bg);
          color: var(--silver);
          font-family: 'Syncopate', sans-serif;
          overflow: hidden;
          height: 100vh;
          width: 100%;
          margin: 0;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .forensic-grain {
          position: fixed;
          top: 0; left: 0; width: 100%; height: 100%;
          pointer-events: none;
          z-index: 100;
          opacity: var(--grain-opacity);
        }

        .forensic-viewport {
          perspective: 2000px;
          width: 100%; height: 100vh;
          display: flex; align-items: center; justify-content: center;
          overflow: hidden;
        }

        .forensic-canvas-3d {
          position: relative;
          width: 800px; height: 500px;
          transform-style: preserve-3d;
          transition: transform 0.8s cubic-bezier(0.16, 1, 0.3, 1);
        }

        .forensic-layer {
          position: absolute;
          inset: 0;
          border: 1px solid rgba(224, 224, 224, 0.1);
          background-size: cover;
          background-position: center;
          transition: transform 0.5s ease;
        }

        .forensic-layer-1 { 
          background-image: url('/background.jpg'); 
          filter: grayscale(1) contrast(1.2) brightness(0.5); 
        }
        .forensic-layer-2 { 
          background-image: url('/background.jpg'); 
          filter: grayscale(1) contrast(1.1) brightness(0.7); 
          opacity: 0.6; 
          mix-blend-mode: screen; 
        }
        .forensic-layer-3 { 
          background-image: url('/background.jpg'); 
          filter: grayscale(1) contrast(1.3) brightness(0.8); 
          opacity: 0.4; 
          mix-blend-mode: overlay; 
        }

        .forensic-contours {
          position: absolute;
          width: 200%; height: 200%;
          top: -50%; left: -50%;
          background-image: repeating-radial-gradient(circle at 50% 50%, transparent 0, transparent 40px, rgba(255,255,255,0.05) 41px, transparent 42px);
          transform: translateZ(120px);
          pointer-events: none;
        }

        .forensic-interface-grid {
          position: absolute;
          inset: 0;
          padding: 4rem;
          display: grid;
          grid-template-columns: 1fr 1fr;
          grid-template-rows: auto 1fr auto;
          z-index: 10;
          pointer-events: none;
        }

        .forensic-title {
          grid-column: 1 / -1;
          align-self: center;
          font-size: clamp(80px, 6.5vw, 160px);
          font-family: 'Oswald', 'Righteous', sans-serif;
          font-weight: 500;
          line-height: 0.9;
          letter-spacing: -0.01em;
          background: linear-gradient(180deg, #e85555 0%, #d63838 30%, #b82525 70%, #6b0f0f 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
          background-clip: text;
          text-shadow: 0 2px 10px rgba(0, 0, 0, 0.5);
          margin-top: 8.5rem;
          filter: contrast(1.05) brightness(1.05);
        }

        .forensic-cta-button {
        pointer-events: auto;
        background: #32363d;
        color: #dbe0e6; /* slightly brighter than before */
        padding: 0.65rem 1.8rem;
        text-decoration: none;
        font-weight: 600;
        font-family: 'Sora', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        font-size: 0.82rem;
        letter-spacing: 0.14em;
        border: 1px solid rgba(184, 192, 204, 0.18);
        border-radius: 999px;
        cursor: pointer;
        position: relative;
        overflow: visible;
        box-shadow: 0 2px 18px rgba(0, 0, 0, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.05);
        transition: background 0.35s ease, color 0.35s ease, box-shadow 0.4s ease, border-color 0.35s ease, transform 0.25s ease;
      }

      .forensic-cta-button:hover {
        background: #78121a; /* cleaner forensic crimson */
        color: #ffffff;      /* strong contrast */
        border-color: rgba(200, 40, 40, 0.5);
        box-shadow:
          0 0 28px rgba(122, 12, 22, 0.65),
          0 4px 24px rgba(0, 0, 0, 0.7),
          inset 0 1px 0 rgba(255, 255, 255, 0.06);
        transform: translateY(-2px);
      }

        /* Drip drops — instant out, animated in */
        .forensic-drip {
          position: absolute;
          bottom: -1px;
          background: #5b0101;
          border-radius: 0 0 50% 50%;
          transform: scaleY(0);
          transform-origin: top center;
          opacity: 0;
          transition: none;
          pointer-events: none;
        }

        .forensic-cta-button:hover .forensic-drip:nth-child(1) {
          opacity: 1; transform: scaleY(1);
          transition: transform 0.42s cubic-bezier(0.4, 0, 0.3, 1) 0.20s, opacity 0.12s ease 0.20s;
        }
        .forensic-cta-button:hover .forensic-drip:nth-child(2) {
          opacity: 1; transform: scaleY(1);
          transition: transform 0.48s cubic-bezier(0.4, 0, 0.3, 1) 0.06s, opacity 0.12s ease 0.06s;
        }
        .forensic-cta-button:hover .forensic-drip:nth-child(3) {
          opacity: 1; transform: scaleY(1);
          transition: transform 0.38s cubic-bezier(0.4, 0, 0.3, 1) 0.28s, opacity 0.12s ease 0.28s;
        }
        .forensic-cta-button:hover .forensic-drip:nth-child(4) {
          opacity: 1; transform: scaleY(1);
          transition: transform 0.44s cubic-bezier(0.4, 0, 0.3, 1) 0.12s, opacity 0.12s ease 0.12s;
        }
        .forensic-cta-button:hover .forensic-drip:nth-child(5) {
          opacity: 1; transform: scaleY(1);
          transition: transform 0.40s cubic-bezier(0.4, 0, 0.3, 1) 0.34s, opacity 0.12s ease 0.34s;
        }

        .forensic-scroll-hint {
          position: absolute;
          bottom: 2rem; left: 50%;
          width: 1px; height: 60px;
          background: linear-gradient(to bottom, var(--silver), transparent);
          animation: forensic-flow 2s infinite ease-in-out;
        }

                .forensic-header-nav {
          display: flex;
          align-items: center;
          gap: 1.25rem;
          pointer-events: auto;
          font-family: 'Sora', sans-serif;
          font-size: 0.72rem;
          letter-spacing: 0.08em;
          text-transform: uppercase;
        }
        .forensic-header-nav a {
          color: rgba(224, 224, 224, 0.75);
          text-decoration: none;
          transition: color 0.2s ease;
        }
        .forensic-header-nav a:hover {
          color: var(--silver);
        }
        .forensic-hero-overlay {
          position: absolute;
          top: 1.25rem;
          right: 1.25rem;
          z-index: 20;
          pointer-events: none;
          text-align: right;
          font-family: monospace;
          font-size: 0.65rem;
          color: var(--accent);
          line-height: 1.5;
          padding: 0.5rem 0.75rem;
          border: 1px solid rgba(255, 60, 0, 0.25);
          background: rgba(10, 10, 10, 0.72);
          backdrop-filter: blur(4px);
        }

        @keyframes forensic-flow {
          0%, 100% { transform: scaleY(0); transform-origin: top; }
          50% { transform: scaleY(1); transform-origin: top; }
          51% { transform: scaleY(1); transform-origin: bottom; }
        }
      `}</style>

      <div className="forensic-hero-body">
        {/* SVG Filter for Grain */}
        <svg style={{ position: 'absolute', width: 0, height: 0 }}>
          <filter id="forensic-grain">
            <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" />
            <feColorMatrix type="saturate" values="0" />
          </filter>
        </svg>

        <div className="forensic-grain" style={{ filter: 'url(#forensic-grain)' }}></div>

        <div className="forensic-interface-grid">
          <div style={{ fontWeight: 700 }}>FORENSIC_CORE v2.1</div>
          <nav className="forensic-header-nav" style={{ justifySelf: 'end' }}>
            <a href="#workflow">Workflow</a>
            <a href="#capabilities">Capabilities</a>
            <a href="#demo">Demo</a>
            <a href="#metrics">Metrics</a>
          </nav>

          <h1 className="forensic-title">EVIDENCE<br />EXTRACTION</h1>

          <div style={{ gridColumn: '1 / -1', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
            <div style={{ fontFamily: 'monospace', fontSize: '0.75rem' }}>
              <p>[ DIGITAL FORENSIC ANALYSIS SUITE ]</p>
              <p>ADVANCED INVESTIGATION & DATA RECOVERY</p>
            </div>
            <div style={{ display: 'flex', gap: '0.75rem' }}>
              <button className="forensic-cta-button" onClick={(e) => {
                e.stopPropagation();
                onBeginAnalysis?.();
              }}>
                LOGIN
                <span className="forensic-drip" style={{ left: '22%', width: '4px', height: '17px' }}></span>
                <span className="forensic-drip" style={{ left: '36%', width: '5px', height: '23px' }}></span>
                <span className="forensic-drip" style={{ left: '51%', width: '3px', height: '14px' }}></span>
                <span className="forensic-drip" style={{ left: '64%', width: '5px', height: '20px' }}></span>
                <span className="forensic-drip" style={{ left: '76%', width: '3px', height: '12px' }}></span>
              </button>
              <button className="forensic-cta-button" onClick={(e) => {
                e.stopPropagation();
                onSignUp?.();
              }}>
                SIGN UP
                <span className="forensic-drip" style={{ left: '22%', width: '4px', height: '17px' }}></span>
                <span className="forensic-drip" style={{ left: '36%', width: '5px', height: '23px' }}></span>
                <span className="forensic-drip" style={{ left: '51%', width: '3px', height: '14px' }}></span>
                <span className="forensic-drip" style={{ left: '64%', width: '5px', height: '20px' }}></span>
                <span className="forensic-drip" style={{ left: '76%', width: '3px', height: '12px' }}></span>
              </button>
            </div>
          </div>
        </div>

        <div className="forensic-viewport">
          <div className="forensic-canvas-3d" ref={canvasRef}>
            <div className="forensic-layer forensic-layer-1" ref={(el) => (layersRef.current[0] = el!)}></div>
            <div className="forensic-layer forensic-layer-2" ref={(el) => (layersRef.current[1] = el!)}></div>
            <div className="forensic-layer forensic-layer-3" ref={(el) => (layersRef.current[2] = el!)}></div>
            <div className="forensic-contours"></div>
            <div className="forensic-hero-overlay">
              <div>ANALYSIS_ID: 034.0522-80MM</div>
              <div>CHAIN_OF_CUSTODY: VERIFIED</div>
            </div>
          </div>
        </div>

        <div className="forensic-scroll-hint"></div>
      </div>
      <StorySections onBeginAnalysis={onBeginAnalysis} onSignUp={onSignUp} />
    </>
  );
};

export default ForensicAnalysisHero;
