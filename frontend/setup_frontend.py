from pathlib import Path

base = Path(__file__).parent

files = {
"tailwind.config.js": r'''/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: { extend: {} },
  plugins: [],
};
''',

"postcss.config.js": r'''export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};
''',

"index.html": r'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>IntelliDoc AI</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
''',

"src/index.css": r'''@tailwind base;
@tailwind components;
@tailwind utilities;

html, body, #root {
  height: 100%;
  margin: 0;
  background-color: #090a0c;
  color: #e5e7eb;
  overflow: hidden;
}
* { box-sizing: border-box; }
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #262a33; border-radius: 999px; }
::-webkit-scrollbar-thumb:hover { background: #363c49; }

.feature-card {
  position: relative;
  overflow: hidden;
  transition: transform 0.18s ease, border-color 0.18s ease;
}
.feature-card:hover {
  transform: translateY(-2px);
  border-color: rgba(255, 255, 255, 0.18);
}
.feature-card::after {
  content: "✦   ·   ✦";
  position: absolute;
  top: 14px;
  right: 16px;
  font-size: 11px;
  letter-spacing: 6px;
  color: rgba(255, 255, 255, 0.45);
  pointer-events: none;
}
''',

"src/main.jsx": r'''import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App.jsx";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
''',

"src/constants/theme.js": r'''export const THEMES = {
  Indigo:  { accent: "#6366f1", soft: "rgba(99,102,241,0.24)" },
  Violet:  { accent: "#8b5cf6", soft: "rgba(139,92,246,0.24)" },
  Emerald: { accent: "#10b981", soft: "rgba(16,185,129,0.22)" },
  Rose:    { accent: "#f43f5e", soft: "rgba(244,63,94,0.22)" },
  Amber:   { accent: "#f59e0b", soft: "rgba(245,158,11,0.22)" },
  Cyan:    { accent: "#06b6d4", soft: "rgba(6,182,212,0.22)" },
  Orange:  { accent: "#f97316", soft: "rgba(249,115,22,0.22)" },
  Blue:    { accent: "#3b82f6", soft: "rgba(59,130,246,0.24)" },
};

export const FONTS = {
  Calibri: "'Calibri', 'Segoe UI', sans-serif",
  Inter:   "'Inter', system-ui, sans-serif",
  Segoe:   "'Segoe UI', Tahoma, sans-serif",
  Georgia: "Georgia, Cambria, serif",
  Mono:    "'Fira Code', Consolas, monospace",
};

export const LANGUAGES = [
  "English", "Hindi", "Spanish", "French", "German", "Japanese",
];
''',

"src/services/api.js": r'''const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function uploadFile(file) {
  const fd = new FormData();
  fd.append("file", file);
  const r = await fetch(`${API}/upload`, { method: "POST", body: fd });
  if (!r.ok) throw new Error("Upload failed");
  return r.json();
}

export async function getDocuments() {
  const r = await fetch(`${API}/documents`);
  if (!r.ok) throw new Error("Failed to load documents");
  return r.json();
}

export async function deleteDocument(id) {
  const r = await fetch(`${API}/documents/${id}`, { method: "DELETE" });
  if (!r.ok) throw new Error("Delete failed");
  return r.json();
}

export async function askQuestion(question, sessionId = "default", language = "English", imageName = null) {
  const r = await fetch(`${API}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      session_id: sessionId,
      language,
      image_name: imageName,
    }),
  });
  if (!r.ok) throw new Error("Chat request failed");
  return r.json();
}

export async function getHistory(sessionId = "default") {
  const r = await fetch(`${API}/history?session_id=${encodeURIComponent(sessionId)}`);
  if (!r.ok) throw new Error("History failed");
  return r.json();
}
''',

"src/App.jsx": r'''import { useEffect, useState } from "react";
import Sidebar from "./components/Sidebar";
import Chat from "./pages/Chat";
import Documents from "./pages/Documents";
import Dashboard from "./pages/Dashboard";
import { THEMES, FONTS } from "./constants/theme";

export default function App() {
  const [view, setView] = useState("chat");
  const [sidebarWidth, setSidebarWidth] = useState(270);
  const [collapsed, setCollapsed] = useState(false);

  const [themeName, setThemeName] = useState(localStorage.getItem("rag_theme") || "Indigo");
  const [fontName, setFontName] = useState(localStorage.getItem("rag_font") || "Calibri");
  const [language, setLanguage] = useState(localStorage.getItem("rag_language") || "English");

  const theme = THEMES[themeName] || THEMES.Indigo;
  const font = FONTS[fontName] || FONTS.Calibri;

  useEffect(() => { localStorage.setItem("rag_theme", themeName); }, [themeName]);
  useEffect(() => { localStorage.setItem("rag_font", fontName); }, [fontName]);
  useEffect(() => { localStorage.setItem("rag_language", language); }, [language]);

  const startResize = (e) => {
    e.preventDefault();
    const startX = e.clientX;
    const startW = sidebarWidth;
    const onMove = (ev) => {
      const next = Math.min(420, Math.max(200, startW + (ev.clientX - startX)));
      setSidebarWidth(next);
    };
    const onUp = () => {
      window.removeEventListener("mousemove", onMove);
      window.removeEventListener("mouseup", onUp);
    };
    window.addEventListener("mousemove", onMove);
    window.addEventListener("mouseup", onUp);
  };

  return (
    <div
      className="flex h-screen w-screen bg-[#090a0c] text-slate-200 overflow-hidden select-none"
      style={{ fontFamily: font, "--accent": theme.accent, "--accent-soft": theme.soft }}
    >
      {!collapsed && (
        <div className="relative h-full shrink-0" style={{ width: `${sidebarWidth}px` }}>
          <Sidebar
            view={view}
            setView={setView}
            onCollapse={() => setCollapsed(true)}
            themeName={themeName}
            setThemeName={setThemeName}
            fontName={fontName}
            setFontName={setFontName}
            language={language}
            setLanguage={setLanguage}
          />
          <div
            onMouseDown={startResize}
            title="Drag to resize sidebar"
            className="absolute top-0 right-0 z-30 h-full w-1.5 cursor-col-resize hover:bg-indigo-500/50 transition-colors"
          />
        </div>
      )}

      <main className="relative flex-1 h-full min-w-0 flex flex-col bg-[#090a0c]">
        {collapsed && (
          <button
            onClick={() => setCollapsed(false)}
            className="absolute top-3.5 left-3.5 z-30 px-3 py-1.5 rounded-lg bg-[#15171d] border border-white/10 text-xs text-slate-300 hover:bg-[#1e222b]"
          >
            ☰ Sidebar
          </button>
        )}
        {view === "chat" && <Chat language={language} theme={theme} setView={setView} />}
        {view === "documents" && <Documents theme={theme} />}
        {view === "dashboard" && <Dashboard theme={theme} setView={setView} />}
      </main>
    </div>
  );
}
''',

"src/components/Sidebar.jsx": r'''import { useEffect, useMemo, useState } from "react";
import { THEMES, FONTS, LANGUAGES } from "../constants/theme";

function timeBucket(ts) {
  const now = new Date();
  const d = new Date(ts || Date.now());
  const diffDays = Math.floor((now - d) / (1000 * 60 * 60 * 24));
  if (diffDays <= 0) return "Today";
  if (diffDays === 1) return "Yesterday";
  return "7 days";
}

export default function Sidebar({
  view, setView, onCollapse,
  themeName, setThemeName, fontName, setFontName, language, setLanguage,
}) {
  const [sessions, setSessions] = useState([]);
  const [activeSession, setActiveSession] = useState(localStorage.getItem("rag_active_session") || "");
  const [search, setSearch] = useState("");
  const [showSettings, setShowSettings] = useState(false);

  const loadSessions = () => {
    try {
      const raw = JSON.parse(localStorage.getItem("rag_sessions") || "[]");
      setSessions(Array.isArray(raw) ? raw : []);
    } catch { setSessions([]); }
  };

  useEffect(() => {
    loadSessions();
    const refresh = () => loadSessions();
    window.addEventListener("sessions-updated", refresh);
    return () => window.removeEventListener("sessions-updated", refresh);
  }, []);

  const createNewChat = () => {
    const id = "chat-" + Date.now();
    const raw = JSON.parse(localStorage.getItem("rag_sessions") || "[]");
    const item = { id, title: "New Chat", pinned: false, createdAt: Date.now(), messages: [] };
    const updated = [item, ...raw];
    localStorage.setItem("rag_sessions", JSON.stringify(updated));
    localStorage.setItem("rag_active_session", id);
    setActiveSession(id);
    setSessions(updated);
    setView("chat");
    window.dispatchEvent(new CustomEvent("switch-session", { detail: id }));
  };

  const selectSession = (id) => {
    localStorage.setItem("rag_active_session", id);
    setActiveSession(id);
    setView("chat");
    window.dispatchEvent(new CustomEvent("switch-session", { detail: id }));
  };

  const deleteSession = (e, id) => {
    e.stopPropagation();
    const raw = JSON.parse(localStorage.getItem("rag_sessions") || "[]").filter((s) => s.id !== id);
    localStorage.setItem("rag_sessions", JSON.stringify(raw));
    setSessions(raw);
    if (activeSession === id) {
      const nextId = raw[0]?.id || "";
      localStorage.setItem("rag_active_session", nextId);
      setActiveSession(nextId);
      window.dispatchEvent(new CustomEvent("switch-session", { detail: nextId }));
    }
  };

  const togglePin = (e, id) => {
    e.stopPropagation();
    const raw = JSON.parse(localStorage.getItem("rag_sessions") || "[]").map((s) =>
      s.id === id ? { ...s, pinned: !s.pinned } : s
    );
    localStorage.setItem("rag_sessions", JSON.stringify(raw));
    setSessions(raw);
  };

  const filtered = useMemo(
    () => sessions.filter((s) => (s.title || "").toLowerCase().includes(search.toLowerCase())),
    [sessions, search]
  );

  const pinned = filtered.filter((s) => s.pinned);
  const grouped = useMemo(() => {
    const map = { Today: [], Yesterday: [], "7 days": [] };
    filtered.filter((s) => !s.pinned).forEach((s) => {
      map[timeBucket(s.createdAt)].push(s);
    });
    return map;
  }, [filtered]);

  const renderChatRow = (s) => {
    const isActive = activeSession === s.id && view === "chat";
    return (
      <div
        key={s.id}
        onClick={() => selectSession(s.id)}
        className={`group flex items-center justify-between px-3 py-2 rounded-xl text-[13px] cursor-pointer transition ${
          isActive ? "bg-[#1c1f26] text-white border border-white/10" : "text-slate-400 hover:bg-[#15171d] hover:text-slate-200"
        }`}
      >
        <div className="flex items-center gap-2 min-w-0">
          <span className="text-xs shrink-0" style={{ color: "var(--accent)" }}>✦</span>
          <span className="truncate">{s.title || "Untitled Chat"}</span>
        </div>
        <div className="opacity-0 group-hover:opacity-100 flex items-center gap-1 shrink-0">
          <button onClick={(e) => togglePin(e, s.id)} className="text-[11px] text-slate-500 hover:text-amber-300 px-1">
            {s.pinned ? "★" : "☆"}
          </button>
          <button onClick={(e) => deleteSession(e, s.id)} className="text-[11px] text-slate-500 hover:text-rose-400 px-1">
            ✕
          </button>
        </div>
      </div>
    );
  };

  return (
    <aside className="h-full bg-[#101216] border-r border-white/10 flex flex-col px-3 py-3">
      <div className="flex items-center justify-between bg-[#181b21] border border-white/10 rounded-2xl px-3 py-2.5 mb-3">
        <div className="flex items-center gap-2.5 min-w-0">
          <div className="w-8 h-8 rounded-xl grid place-items-center text-white font-bold text-xs shrink-0 shadow-lg" style={{ background: "var(--accent)" }}>
            ID
          </div>
          <div className="min-w-0">
            <p className="text-[13px] font-semibold text-white truncate">IntelliDoc AI</p>
            <p className="text-[11px] text-slate-400 truncate">Fast and reliable</p>
          </div>
        </div>
        <button onClick={onCollapse} title="Collapse sidebar" className="text-slate-400 hover:text-white px-1.5 py-0.5 text-sm">‹</button>
      </div>

      <div className="flex items-center bg-[#16181d] border border-white/10 rounded-xl px-3 py-2 mb-3">
        <span className="text-slate-500 mr-2 text-xs">🔍</span>
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search"
          className="bg-transparent outline-none text-xs text-slate-200 w-full placeholder:text-slate-500"
        />
        <span className="text-[10px] text-slate-500 border border-white/10 rounded px-1.5 py-0.5">/</span>
      </div>

      <nav className="space-y-1 mb-3">
        <button
          onClick={() => setView("dashboard")}
          className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-[13px] transition ${
            view === "dashboard" ? "bg-[#1c1f26] text-white border border-white/10" : "text-slate-400 hover:bg-[#15171d] hover:text-slate-200"
          }`}
        >
          <span>🏠</span><span>Home / Dashboard</span>
        </button>
        <button
          onClick={() => setView("chat")}
          className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-[13px] font-medium transition ${
            view === "chat" ? "bg-[#1c1f26] text-white border border-white/10" : "text-slate-400 hover:bg-[#15171d] hover:text-slate-200"
          }`}
        >
          <span style={{ color: "var(--accent)" }}>✦</span><span>Chat</span>
        </button>
        <button
          onClick={() => setView("documents")}
          className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-[13px] transition ${
            view === "documents" ? "bg-[#1c1f26] text-white border border-white/10" : "text-slate-400 hover:bg-[#15171d] hover:text-slate-200"
          }`}
        >
          <span>📄</span><span>Documents / Prompt Library</span>
        </button>
        <button
          onClick={() => setShowSettings((v) => !v)}
          className="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-[13px] text-slate-400 hover:bg-[#15171d] hover:text-slate-200 transition"
        >
          <span>⚙</span><span>Theme / Font / Language</span>
        </button>
      </nav>

      {showSettings && (
        <div className="mb-3 p-3 rounded-2xl bg-[#15181e] border border-white/10 space-y-3 text-xs">
          <div>
            <p className="text-slate-400 mb-1.5">Accent Theme (8 colors)</p>
            <div className="flex flex-wrap gap-2">
              {Object.entries(THEMES).map(([name, t]) => (
                <button
                  key={name}
                  onClick={() => setThemeName(name)}
                  title={name}
                  className={`w-5 h-5 rounded-full border-2 transition ${
                    themeName === name ? "border-white scale-110" : "border-transparent opacity-80 hover:opacity-100"
                  }`}
                  style={{ background: t.accent }}
                />
              ))}
            </div>
          </div>
          <div>
            <p className="text-slate-400 mb-1">Font Family</p>
            <select
              value={fontName}
              onChange={(e) => setFontName(e.target.value)}
              className="w-full bg-[#0f1115] border border-white/10 rounded-lg px-2 py-1.5 text-slate-200 outline-none"
            >
              {Object.keys(FONTS).map((f) => <option key={f} value={f}>{f}</option>)}
            </select>
          </div>
          <div>
            <p className="text-slate-400 mb-1">Response Language</p>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="w-full bg-[#0f1115] border border-white/10 rounded-lg px-2 py-1.5 text-slate-200 outline-none"
            >
              {LANGUAGES.map((l) => <option key={l} value={l}>{l}</option>)}
            </select>
          </div>
        </div>
      )}

      <div className="flex items-center justify-between px-1 mb-1.5">
        <span className="text-[11px] uppercase tracking-wider text-slate-500">Chat History</span>
        <button onClick={createNewChat} title="New Chat" className="text-slate-400 hover:text-white text-sm leading-none px-1">＋</button>
      </div>

      <div className="flex-1 overflow-y-auto space-y-3 pr-1">
        {pinned.length > 0 && (
          <div>
            <p className="text-[11px] text-slate-500 px-1 mb-1">Pinned</p>
            <div className="space-y-1">{pinned.map(renderChatRow)}</div>
          </div>
        )}
        {["Today", "Yesterday", "7 days"].map((group) =>
          grouped[group]?.length ? (
            <div key={group}>
              <p className="text-[11px] text-slate-500 px-1 mb-1">{group}</p>
              <div className="space-y-1">{grouped[group].map(renderChatRow)}</div>
            </div>
          ) : null
        )}
        {filtered.length === 0 && (
          <div className="text-xs text-slate-500 px-2 py-4">
            No chats yet. Click <strong>＋</strong> to start.
          </div>
        )}
      </div>

      <div className="pt-2 mt-2 border-t border-white/10 flex items-center justify-between gap-2">
        <button
          onClick={() => setShowSettings((v) => !v)}
          className="flex-1 px-3 py-2 rounded-xl bg-[#16181d] border border-white/10 text-xs text-slate-300 hover:bg-[#1e222b]"
        >
          ⚙ Settings
        </button>
        <button
          onClick={() => alert("Login / Auth will be added in the future phase.")}
          className="px-3 py-2 rounded-xl bg-[#16181d] border border-white/10 text-xs text-slate-300 hover:bg-[#1e222b]"
        >
          👤 Sign In
        </button>
      </div>
    </aside>
  );
}
''',

"src/pages/Chat.jsx": r'''import { useEffect, useRef, useState } from "react";
import { askQuestion, uploadFile } from "../services/api";

const FEATURE_CARDS = [
  {
    title: "Task Automation / Smart RAG",
    desc: "Automates answers from your uploaded PDFs, DOCX and TXT with page citations.",
    icon: "⚙",
    gradient: "from-blue-600/35 via-slate-900/40 to-[#0f1218]",
  },
  {
    title: "Multi-language Support",
    desc: "Communicates fluently in English, Hindi, Spanish and more.",
    icon: "文A",
    gradient: "from-amber-600/35 via-slate-900/40 to-[#0f1218]",
  },
  {
    title: "Image & Doc Upload",
    desc: "Attach images or upload documents directly from the chat panel.",
    icon: "🖼",
    gradient: "from-purple-600/35 via-slate-900/40 to-[#0f1218]",
  },
  {
    title: "Source Citations",
    desc: "Provides quick, grounded answers with document page references.",
    icon: "</>",
    gradient: "from-cyan-600/35 via-slate-900/40 to-[#0f1218]",
  },
];

const QUICK_PROMPTS = [
  "Summarize the uploaded document",
  "What is the leave policy?",
  "Extract key dates and rules",
  "List the main topics with page citations",
];

export default function Chat({ language, theme }) {
  const [sessionId, setSessionId] = useState(localStorage.getItem("rag_active_session") || "");
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [showPlus, setShowPlus] = useState(false);
  const [attached, setAttached] = useState(null);

  const docInputRef = useRef(null);
  const imgInputRef = useRef(null);
  const bottomRef = useRef(null);

  const loadSession = (id) => {
    setSessionId(id);
    if (!id) { setMessages([]); return; }
    const raw = JSON.parse(localStorage.getItem("rag_sessions") || "[]");
    const found = raw.find((s) => s.id === id);
    setMessages(found?.messages || []);
  };

  useEffect(() => {
    loadSession(sessionId);
    const onSwitch = (e) => loadSession(e.detail);
    window.addEventListener("switch-session", onSwitch);
    return () => window.removeEventListener("switch-session", onSwitch);
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const ensureSession = () => {
    if (sessionId) return sessionId;
    const id = "chat-" + Date.now();
    localStorage.setItem("rag_active_session", id);
    const raw = JSON.parse(localStorage.getItem("rag_sessions") || "[]");
    raw.unshift({ id, title: "New Chat", pinned: false, createdAt: Date.now(), messages: [] });
    localStorage.setItem("rag_sessions", JSON.stringify(raw));
    setSessionId(id);
    window.dispatchEvent(new Event("sessions-updated"));
    return id;
  };

  const saveMessages = (id, msgs) => {
    if (!id) return;
    const raw = JSON.parse(localStorage.getItem("rag_sessions") || "[]");
    const idx = raw.findIndex((s) => s.id === id);
    const title = msgs.find((m) => m.role === "user")?.text?.slice(0, 42) || "New Chat";
    if (idx >= 0) {
      raw[idx].messages = msgs;
      raw[idx].title = title;
    } else {
      raw.unshift({ id, title, pinned: false, createdAt: Date.now(), messages: msgs });
    }
    localStorage.setItem("rag_sessions", JSON.stringify(raw));
    window.dispatchEvent(new Event("sessions-updated"));
  };

  const handleDocUpload = async (file) => {
    if (!file) return;
    setLoading(true);
    try {
      const res = await uploadFile(file);
      setAttached({ type: "doc", name: file.name, status: res.status, chunks: res.num_chunks });
    } catch {
      alert("Document upload failed. Make sure backend is running on port 8000.");
    }
    setLoading(false);
  };

  const handleImageAttach = (file) => {
    if (!file) return;
    const url = URL.createObjectURL(file);
    setAttached({ type: "image", name: file.name, url });
  };

  const sendMessage = async (overrideText = null) => {
    const q = (overrideText ?? input).trim();
    const currentAttached = attached;
    if ((!q && !currentAttached) || loading) return;

    const id = ensureSession();
    const imageName = currentAttached?.type === "image" ? currentAttached.name : null;
    const displayText = currentAttached
      ? `${q || "Describe this attachment"}\n[Attached ${currentAttached.type}: ${currentAttached.name}]`
      : q;

    const next = [...messages, { role: "user", text: displayText }];
    setMessages(next);
    saveMessages(id, next);
    setInput("");
    setAttached(null);
    setShowPlus(false);
    setLoading(true);

    try {
      const res = await askQuestion(
        q || `User attached ${currentAttached?.type || "file"}: ${currentAttached?.name || ""}`,
        id,
        language,
        imageName
      );
      const done = [...next, { role: "bot", text: res.answer, sources: res.sources || [] }];
      setMessages(done);
      saveMessages(id, done);
    } catch {
      const err = [
        ...next,
        { role: "bot", text: "Error contacting the backend. Make sure FastAPI and Ollama are running." },
      ];
      setMessages(err);
      saveMessages(id, err);
    }
    setLoading(false);
  };

  const exportChat = () => {
    const text = messages
      .map((m) =>
        `${m.role === "user" ? "USER" : "AI"}:\n${m.text}\n${
          m.sources?.length
            ? "\nSources:\n" + m.sources.map((s, i) => `[${i + 1}] ${s.filename} (page ${s.page})`).join("\n")
            : ""
        }`
      )
      .join("\n\n------------------------\n\n");

    const blob = new Blob([text || "No chat messages yet."], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `intellidoc-chat-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex flex-col h-full w-full bg-[#090a0c] relative">
      <div className="h-14 px-6 flex items-center justify-end gap-2.5 shrink-0">
        <span className="mr-auto text-xs text-slate-500">
          Language: <strong className="text-slate-300">{language}</strong>
        </span>
        <button
          onClick={exportChat}
          className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-[#16181d] border border-white/10 text-xs text-slate-200 hover:bg-[#1f232c] transition"
        >
          <span>⬆</span><span>Export Chat</span>
        </button>
        <button
          style={{ background: theme.accent }}
          className="px-4 py-1.5 rounded-xl text-xs font-semibold text-white shadow-lg"
        >
          RAG Ready
        </button>
        <button className="w-8 h-8 rounded-xl bg-[#16181d] border border-white/10 grid place-items-center text-xs text-slate-300">
          🔔
        </button>
      </div>

      {messages.length === 0 ? (
        <div className="flex-1 overflow-y-auto flex flex-col items-center justify-center px-6">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-semibold text-white tracking-tight">
              Welcome to IntelliDoc AI.
            </h1>
            <p className="text-sm text-slate-400 mt-2">
              Uses multiple sources and tools to answer questions with citations
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5 w-full max-w-5xl">
            {FEATURE_CARDS.map((c) => (
              <div
                key={c.title}
                className={`feature-card rounded-2xl p-5 bg-gradient-to-br ${c.gradient} border border-white/10`}
              >
                <div className="text-xl mb-3 text-white/90">{c.icon}</div>
                <h3 className="text-sm font-semibold text-white mb-1.5">{c.title}</h3>
                <p className="text-xs text-slate-400 leading-relaxed pr-2">{c.desc}</p>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="flex-1 overflow-y-auto px-6 py-4">
          <div className="max-w-4xl mx-auto space-y-4">
            {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[82%] rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap border ${
                    m.role === "user" ? "text-white border-transparent" : "bg-[#15181f] text-slate-200 border-white/10"
                  }`}
                  style={m.role === "user" ? { background: theme.accent } : {}}
                >
                  {m.text}
                  {m.sources?.length > 0 && (
                    <div className="mt-3 border-t border-white/10 pt-2 space-y-1.5">
                      {m.sources.map((s, j) => (
                        <div key={j} className="text-xs text-slate-400">
                          <span className="font-semibold text-slate-200">[{j + 1}]</span>{" "}
                          {s.filename} — page {s.page}{" "}
                          <span className="text-slate-500">(score {s.score})</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
            {loading && <div className="text-xs text-slate-400 px-2">Thinking…</div>}
            <div ref={bottomRef} />
          </div>
        </div>
      )}

      <div className="px-6 pb-4 pt-2 shrink-0">
        <div className="max-w-4xl mx-auto">
          {messages.length === 0 && (
            <div className="flex flex-wrap gap-2 mb-3">
              {QUICK_PROMPTS.map((p) => (
                <button
                  key={p}
                  onClick={() => setInput(p)}
                  className="px-3.5 py-1.5 rounded-full bg-[#13151a] border border-white/10 text-xs text-slate-300 hover:bg-[#1b1f28] transition"
                >
                  {p}
                </button>
              ))}
            </div>
          )}

          {attached && (
            <div className="mb-2 inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-[#15181f] border border-white/10 text-xs">
              {attached.type === "image" ? (
                <img src={attached.url} alt="" className="w-6 h-6 rounded object-cover" />
              ) : (
                <span>📄</span>
              )}
              <span className="text-slate-200">{attached.name}</span>
              {attached.chunks != null && (
                <span className="text-emerald-400">({attached.chunks} chunks • {attached.status})</span>
              )}
              <button onClick={() => setAttached(null)} className="text-slate-400 hover:text-white ml-1">✕</button>
            </div>
          )}

          <div className="relative flex items-center bg-[#14161b] border border-white/10 rounded-2xl px-3 py-2.5 focus-within:border-indigo-500/60 transition">
            <div className="relative">
              <button
                onClick={() => setShowPlus((v) => !v)}
                title="Upload document or attach image"
                className="w-8 h-8 rounded-xl bg-[#20242e] hover:bg-[#2a2f3c] text-slate-200 grid place-items-center text-lg font-medium mr-2 transition"
              >
                +
              </button>

              {showPlus && (
                <div className="absolute bottom-11 left-0 w-56 bg-[#181b22] border border-white/10 rounded-xl p-1.5 shadow-2xl z-40 text-xs">
                  <button
                    onClick={() => { setShowPlus(false); docInputRef.current?.click(); }}
                    className="w-full text-left px-3 py-2 rounded-lg hover:bg-white/10 flex items-center gap-2 text-slate-200"
                  >
                    📄 Upload Document (RAG)
                  </button>
                  <button
                    onClick={() => { setShowPlus(false); imgInputRef.current?.click(); }}
                    className="w-full text-left px-3 py-2 rounded-lg hover:bg-white/10 flex items-center gap-2 text-slate-200"
                  >
                    🖼 Attach Image
                  </button>
                </div>
              )}

              <input ref={docInputRef} type="file" accept=".pdf,.docx,.txt,.md" className="hidden" onChange={(e) => handleDocUpload(e.target.files?.[0])} />
              <input ref={imgInputRef} type="file" accept="image/*" className="hidden" onChange={(e) => handleImageAttach(e.target.files?.[0])} />
            </div>

            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  sendMessage();
                }
              }}
              placeholder="Ask me anything..."
              className="flex-1 bg-transparent outline-none text-sm text-slate-100 placeholder:text-slate-500 px-1"
            />

            <button
              onClick={() => sendMessage()}
              disabled={loading}
              className="w-8 h-8 rounded-full text-white grid place-items-center text-sm font-bold disabled:opacity-40 ml-2"
              style={{ background: theme.accent }}
            >
              ↑
            </button>
          </div>

          <div className="flex items-center justify-between mt-2.5 px-1 text-xs text-slate-400">
            <button onClick={() => setInput(QUICK_PROMPTS[0])} className="flex items-center gap-1.5 hover:text-slate-200">
              <span style={{ color: theme.accent }}>✦</span><span>Saved prompts</span>
            </button>
            <button
              onClick={() => docInputRef.current?.click()}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#14161b] border border-white/10 hover:bg-[#1e222b]"
            >
              <span>📎</span><span>Attach content</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
''',

"src/pages/Documents.jsx": r'''import { useEffect, useRef, useState } from "react";
import { getDocuments, uploadFile, deleteDocument } from "../services/api";

export default function Documents({ theme }) {
  const [docs, setDocs] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [drag, setDrag] = useState(false);
  const inputRef = useRef(null);

  const refresh = () => getDocuments().then(setDocs).catch(() => {});
  useEffect(() => { refresh(); }, []);

  const handleFiles = async (files) => {
    if (!files?.length) return;
    setUploading(true);
    for (const f of files) {
      try { await uploadFile(f); }
      catch { alert(`Failed to upload ${f.name}`); }
    }
    setUploading(false);
    refresh();
  };

  return (
    <div className="flex-1 overflow-y-auto px-8 py-6">
      <h2 className="text-2xl font-bold text-white mb-6">Documents</h2>

      <div
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); handleFiles(e.dataTransfer.files); }}
        onClick={() => inputRef.current?.click()}
        className={`border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer transition ${
          drag ? "border-indigo-400 bg-indigo-500/10" : "border-white/15 bg-[#13151a] hover:border-white/30"
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          multiple
          accept=".pdf,.docx,.txt,.md,.png,.jpg,.jpeg,.webp"
          className="hidden"
          onChange={(e) => handleFiles(e.target.files)}
        />
        <p className="text-slate-200 font-medium">
          {uploading ? "Uploading & indexing…" : "Click or drag files here to upload"}
        </p>
        <p className="text-xs text-slate-500 mt-1">PDF, DOCX, TXT, MD (and PNG/JPG)</p>
      </div>

      <div className="mt-8 bg-[#13151a] rounded-2xl border border-white/10 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-[#181b22] text-slate-400 text-xs uppercase">
            <tr>
              <th className="text-left px-6 py-3">Name</th>
              <th className="text-left px-6 py-3">Type</th>
              <th className="text-left px-6 py-3">Pages</th>
              <th className="text-left px-6 py-3">Chunks</th>
              <th className="text-left px-6 py-3">Status</th>
              <th className="text-right px-6 py-3">Actions</th>
            </tr>
          </thead>
          <tbody>
            {docs.map((d) => (
              <tr key={d.id} className="border-t border-white/5">
                <td className="px-6 py-3 font-medium text-slate-200">{d.filename}</td>
                <td className="px-6 py-3 text-slate-400 uppercase text-xs">{d.file_type}</td>
                <td className="px-6 py-3 text-slate-400">{d.num_pages}</td>
                <td className="px-6 py-3 text-slate-400">{d.num_chunks}</td>
                <td className="px-6 py-3">
                  <span className={`px-2.5 py-1 rounded-full text-xs ${
                    d.status === "ready" ? "bg-emerald-500/15 text-emerald-400" : "bg-amber-500/15 text-amber-300"
                  }`}>
                    {d.status}
                  </span>
                </td>
                <td className="px-6 py-3 text-right">
                  <button
                    onClick={async () => { await deleteDocument(d.id); refresh(); }}
                    className="text-rose-400 hover:underline text-xs"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
            {docs.length === 0 && (
              <tr>
                <td colSpan={6} className="px-6 py-10 text-center text-slate-500">
                  No documents uploaded yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
''',

"src/pages/Dashboard.jsx": r'''import { useEffect, useState } from "react";
import { getDocuments } from "../services/api";

export default function Dashboard({ theme, setView }) {
  const [docs, setDocs] = useState([]);

  useEffect(() => {
    getDocuments().then(setDocs).catch(() => {});
  }, []);

  const ready = docs.filter((d) => d.status === "ready").length;
  const chunks = docs.reduce((s, d) => s + (d.num_chunks || 0), 0);
  const pages = docs.reduce((s, d) => s + (d.num_pages || 0), 0);

  const Card = ({ label, value }) => (
    <div className="bg-[#13151a] rounded-2xl p-5 border border-white/10">
      <p className="text-xs text-slate-400">{label}</p>
      <p className="text-3xl font-bold text-white mt-1">{value}</p>
    </div>
  );

  return (
    <div className="flex-1 overflow-y-auto px-8 py-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white">Dashboard</h2>
        <button
          onClick={() => setView("chat")}
          style={{ background: theme.accent }}
          className="px-4 py-2 rounded-xl text-xs font-semibold text-white"
        >
          Go to Chat →
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card label="Documents" value={docs.length} />
        <Card label="Ready to query" value={ready} />
        <Card label="Total pages" value={pages} />
        <Card label="Vector chunks" value={chunks} />
      </div>

      <div className="mt-8 bg-[#13151a] rounded-2xl border border-white/10 overflow-hidden">
        <div className="px-6 py-4 border-b border-white/10 font-semibold text-slate-200 text-sm">
          Recent documents
        </div>
        <table className="w-full text-sm">
          <thead className="bg-[#181b22] text-slate-400 text-xs uppercase">
            <tr>
              <th className="text-left px-6 py-3">Name</th>
              <th className="text-left px-6 py-3">Pages</th>
              <th className="text-left px-6 py-3">Chunks</th>
              <th className="text-left px-6 py-3">Status</th>
            </tr>
          </thead>
          <tbody>
            {docs.slice(0, 6).map((d) => (
              <tr key={d.id} className="border-t border-white/5">
                <td className="px-6 py-3 font-medium text-slate-200">{d.filename}</td>
                <td className="px-6 py-3 text-slate-400">{d.num_pages}</td>
                <td className="px-6 py-3 text-slate-400">{d.num_chunks}</td>
                <td className="px-6 py-3">
                  <span className={`px-2.5 py-1 rounded-full text-xs ${
                    d.status === "ready" ? "bg-emerald-500/15 text-emerald-400" : "bg-amber-500/15 text-amber-300"
                  }`}>
                    {d.status}
                  </span>
                </td>
              </tr>
            ))}
            {docs.length === 0 && (
              <tr>
                <td colSpan={4} className="px-6 py-10 text-center text-slate-500">
                  No documents yet — upload one in Documents.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
''',
}

for rel_path, content in files.items():
    target = base / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    print("Created:", target)