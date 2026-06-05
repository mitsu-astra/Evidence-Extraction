import React, { useState, useRef, useEffect } from 'react';
import { cn } from '@/lib/utils';
import { apiUrl } from '@/lib/api';

/* ── Types ─────────────────────────────────────────────────────────────────── */
interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
  sources?: { text: string; source: string }[];
}

interface ForensicRagChatProps {
  analysisReady?: boolean;
  initialHistory?: any[];
}

/* ── Component ─────────────────────────────────────────────────────────────── */
const ForensicRagChat: React.FC<ForensicRagChatProps> = ({ analysisReady = false, initialHistory = [] }) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      role: 'system',
      content:
        '🔍 **Forensic RAG Assistant** ready.\n\nAsk me anything about the uploaded evidence — files, timeline, suspicious items, encrypted data, network artifacts, etc.',
      timestamp: new Date(),
    },
  ]);

  // Load initial history when provided
  useEffect(() => {
    if (initialHistory && initialHistory.length > 0) {
        const loadedMessages: Message[] = initialHistory.flatMap((h: any) => [
            {
                id: `user_${h.id || crypto.randomUUID()}`,
                role: 'user',
                content: h.query,
                timestamp: new Date(h.created_at)
            },
            {
                id: `ast_${h.id || crypto.randomUUID()}`,
                role: 'assistant',
                content: h.response,
                timestamp: new Date(h.created_at)
            }
        ]);
        
        setMessages([
            {
              id: 'welcome',
              role: 'system',
              content: '🔍 **Forensic RAG Assistant** loaded from archived case.',
              timestamp: new Date(),
            },
            ...loadedMessages
        ]);
        
        // Also capture the chat session ID so continuing the chat uses the same context if backend tracks it.
        // History items have analysis_id but maybe we can just let it continue normally.
    }
  }, [initialHistory]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [ragReady, setRagReady] = useState(false);
  const [chatId, setChatId] = useState<string>('');
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  /* auto-scroll — use rAF for smoother performance */
  useEffect(() => {
    requestAnimationFrame(() => {
      bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
    });
  }, [messages]);

  /* poll RAG readiness — stops polling once ready */
  useEffect(() => {
    let cancelled = false;
    let intervalId: ReturnType<typeof setInterval> | null = null;
    const check = async () => {
      try {
        const res = await fetch(apiUrl('/api/rag/status'));
        if (!res.ok) return;
        const data = await res.json();
        if (!cancelled) {
          setRagReady(data.ready);
          // Stop polling once RAG is ready — no need to keep hitting the server
          if (data.ready && intervalId) {
            clearInterval(intervalId);
            intervalId = null;
          }
        }
      } catch {
        /* backend offline */
      }
    };
    check();
    intervalId = setInterval(check, 3000);
    return () => {
      cancelled = true;
      if (intervalId) clearInterval(intervalId);
    };
  }, []);

  /* ── send message ──────────────────────────────────────────────────────── */
  const send = async () => {
    const query = input.trim();
    if (!query || isLoading) return;

    const userMsg: Message = {
      id: crypto.randomUUID(),
      role: 'user',
      content: query,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setIsLoading(true);

    try {
      const res = await fetch(apiUrl('/api/rag/chat'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, top_k: 5, use_llm: true, chat_id: chatId || undefined }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.error || 'Request failed');
      }

      const data = await res.json();
      if (data.chat_id && !chatId) {
        setChatId(data.chat_id);
      }

      const assistantMsg: Message = {
        id: crypto.randomUUID(),
        role: data.rejected ? 'system' : 'assistant',
        content: data.answer,
        timestamp: new Date(),
        sources: data.rejected ? undefined : data.context,
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      const errMsg: Message = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: `⚠ ${err instanceof Error ? err.message : 'Unknown error'}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  };

  /* ── quick-prompt chips ────────────────────────────────────────────────── */
  const quickPrompts = [
    'Give me a summary of the report',
    'List all suspicious files',
    'Are there any deleted files?',
    'Show encrypted items',
    'What are the network artifacts?',
    'Show the timeline of events',
  ];

  /* ── render helpers ────────────────────────────────────────────────────── */
  const renderMarkdown = (text: string) => {
    // very lightweight: bold, code blocks, bullet lists
    let html = text
      .replace(/```([\s\S]*?)```/g, '<pre class="bg-black/50 rounded p-2 text-xs overflow-x-auto my-1 whitespace-pre-wrap">$1</pre>')
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/^• /gm, '&bull; ')
      .replace(/\n/g, '<br/>');
    return <span dangerouslySetInnerHTML={{ __html: html }} />;
  };

  /* ── Locked state when no analysis has been run ─────────────────────── */
  if (!analysisReady) {
    return (
      <div className="flex flex-col h-[75vh] rounded-xl overflow-hidden border border-gray-700/60 bg-black/40 backdrop-blur-md items-center justify-center gap-6">
        <div className="flex flex-col items-center gap-4 px-8 text-center">
          <div className="w-16 h-16 rounded-full bg-gray-800/80 border border-gray-700 flex items-center justify-center">
            <svg xmlns="http://www.w3.org/2000/svg" className="w-8 h-8 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M16.5 10.5V6.75a4.5 4.5 0 10-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 002.25-2.25v-6.75a2.25 2.25 0 00-2.25-2.25H6.75a2.25 2.25 0 00-2.25 2.25v6.75a2.25 2.25 0 002.25 2.25z" />
            </svg>
          </div>
          <h3 className="text-lg font-bold tracking-widest uppercase text-gray-300">RAG Assistant Locked</h3>
          <p className="text-sm text-gray-500 max-w-xs">
            Upload and analyze a forensic disk image first. The assistant will unlock once the analysis and vectorization are complete.
          </p>
          <div className="mt-2 flex items-center gap-2 px-4 py-2 rounded-lg bg-yellow-900/30 border border-yellow-800/40">
            <span className="w-2 h-2 rounded-full bg-yellow-500"></span>
            <span className="text-xs text-yellow-400 tracking-wider uppercase">Awaiting analysis…</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div 
      className="flex flex-col h-[75vh] rounded-xl overflow-hidden border border-gray-700/60 bg-black/40 backdrop-blur-md"
      style={{ fontFamily: "'Oswald', 'Righteous', sans-serif", letterSpacing: '0.02em' }}
    >
      {/* ── Header ───────────────────────────────────────────────────────── */}
      <div className="flex items-center gap-3 px-5 py-3 border-b border-gray-700/60 bg-black/30">
        <div className={cn('w-2.5 h-2.5 rounded-full', ragReady ? 'bg-green-500 animate-pulse' : 'bg-yellow-500 animate-pulse')} />
        <h3 className="text-sm font-bold tracking-widest uppercase text-gray-200">
          Forensic RAG Assistant
        </h3>
        <span className="ml-auto text-[10px] tracking-wider text-gray-500 uppercase">
          {ragReady ? 'Ready — Evidence indexed' : 'Indexing evidence…'}
        </span>
      </div>

      {/* ── Messages ─────────────────────────────────────────────────────── */}
      <div className="flex-1 overflow-y-auto px-5 py-4 space-y-4 scrollbar-thin scrollbar-thumb-gray-700">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={cn(
              'max-w-[85%] rounded-lg px-4 py-3 text-sm leading-relaxed',
              msg.role === 'user'
                ? 'ml-auto bg-red-900/40 border border-red-800/50 text-gray-100'
                : msg.role === 'system'
                ? 'mx-auto bg-gray-800/60 border border-gray-700/40 text-gray-300 text-center text-xs'
                : 'mr-auto bg-gray-800/60 border border-gray-700/40 text-gray-200'
            )}
          >
            {msg.role === 'assistant' || msg.role === 'system'
              ? renderMarkdown(msg.content)
              : msg.content}

            {/* sources accordion */}
            {msg.sources && msg.sources.length > 0 && (
              <details className="mt-2 text-[10px] text-gray-500">
                <summary className="cursor-pointer hover:text-gray-400 uppercase tracking-widest">
                  Sources ({msg.sources.length})
                </summary>
                <ul className="mt-1 space-y-1 pl-3">
                  {msg.sources.map((s, i) => (
                    <li key={i} className="text-gray-500">
                      <span className="text-gray-400 font-medium">{s.source}</span>
                    </li>
                  ))}
                </ul>
              </details>
            )}
          </div>
        ))}

        {isLoading && (
          <div className="mr-auto bg-gray-800/60 border border-gray-700/40 rounded-lg px-4 py-3 text-sm text-gray-400 flex items-center gap-2">
            <span className="animate-pulse">●</span>
            <span className="animate-pulse delay-150">●</span>
            <span className="animate-pulse delay-300">●</span>
            <span className="ml-2 text-xs">Searching forensic data…</span>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* ── Quick prompts ────────────────────────────────────────────────── */}
      {messages.length <= 2 && (
        <div className="px-5 pb-2 flex flex-wrap gap-2">
          {quickPrompts.map((p) => (
            <button
              key={p}
              onClick={() => {
                setInput(p);
                setTimeout(() => {
                  setInput(p);
                  send();
                }, 50);
              }}
              disabled={!ragReady || isLoading}
              className="text-[10px] px-3 py-1.5 rounded-full border border-gray-700 bg-gray-800/60 text-gray-400 hover:border-red-700 hover:text-gray-200 transition-all disabled:opacity-40 disabled:cursor-not-allowed"
              style={{ fontFamily: "'Oswald', 'Righteous', sans-serif" }}
            >
              {p}
            </button>
          ))}
        </div>
      )}

      {/* ── Input ────────────────────────────────────────────────────────── */}
      <div className="flex items-center gap-2 px-4 py-3 border-t border-gray-700/60 bg-black/30">
        <input
          ref={inputRef}
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={ragReady ? 'Ask about the forensic report…' : 'Indexing evidence, please wait…'}
          disabled={!ragReady || isLoading}
          className="flex-1 bg-gray-800/60 border border-gray-700 rounded-lg px-4 py-2.5 text-sm text-gray-100 placeholder-gray-500 focus:outline-none focus:border-red-700 transition-colors disabled:opacity-40"
          style={{ fontFamily: "'Oswald', 'Righteous', sans-serif" }}
        />
        <button
          onClick={send}
          disabled={!ragReady || isLoading || !input.trim()}
          className="px-5 py-2.5 rounded-lg bg-red-800 hover:bg-red-700 text-white text-sm font-bold tracking-wider uppercase transition-all disabled:opacity-40 disabled:cursor-not-allowed"
          style={{ fontFamily: "'Oswald', 'Righteous', sans-serif" }}
        >
          {isLoading ? '…' : 'Send'}
        </button>
      </div>
    </div>
  );
};

export default ForensicRagChat;
