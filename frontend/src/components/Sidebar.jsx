import { useEffect, useMemo, useState } from "react";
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

  // Fresh Home / New Chat: clears active session -> shows Welcome screen
  const startFreshChat = () => {
    localStorage.setItem("rag_active_session", "");
    setActiveSession("");
    setView("chat");
    window.dispatchEvent(new CustomEvent("switch-session", { detail: "" }));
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

      {/* New Chat button above nav/chat */}
      <button
        onClick={startFreshChat}
        className="w-full flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl text-[13px] font-semibold text-white mb-3 border transition hover:opacity-95 shadow-lg"
        style={{
          background: "var(--accent)",
          borderColor: "var(--accent)",
        }}
      >
        <span className="text-base leading-none">＋</span>
        <span>New Chat</span>
      </button>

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
        <button onClick={startFreshChat} title="New Chat" className="text-slate-400 hover:text-white text-sm leading-none px-1">＋</button>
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
            No chats yet. Click <strong>＋ New Chat</strong> to start.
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