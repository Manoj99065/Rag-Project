import { useEffect, useRef, useState } from "react";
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
  "इस PDF में सारा क्या लिखा है दे मुझे",
  "Extract key dates and rules",
  "List the main topics with page citations",
];

export default function Chat({ language, theme }) {
  const [sessionId, setSessionId] = useState(
    localStorage.getItem("rag_active_session") || ""
  );
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [showPlus, setShowPlus] = useState(false);
  const [attached, setAttached] = useState(null);

  const docInputRef = useRef(null);
  const imgInputRef = useRef(null);
  const bottomRef = useRef(null);

  const loadSession = (id) => {
    setSessionId(id || "");
    setAttached(null);
    setInput("");
    setShowPlus(false);
    if (!id) {
      setMessages([]);
      return;
    }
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
    raw.unshift({
      id,
      title: "New Chat",
      pinned: false,
      createdAt: Date.now(),
      messages: [],
    });
    localStorage.setItem("rag_sessions", JSON.stringify(raw));
    setSessionId(id);
    window.dispatchEvent(new Event("sessions-updated"));
    return id;
  };

  const saveMessages = (id, msgs) => {
    if (!id) return;
    const raw = JSON.parse(localStorage.getItem("rag_sessions") || "[]");
    const idx = raw.findIndex((s) => s.id === id);
    const title =
      msgs.find((m) => m.role === "user")?.text?.slice(0, 42) || "New Chat";
    if (idx >= 0) {
      raw[idx].messages = msgs;
      raw[idx].title = title;
    } else {
      raw.unshift({
        id,
        title,
        pinned: false,
        createdAt: Date.now(),
        messages: msgs,
      });
    }
    localStorage.setItem("rag_sessions", JSON.stringify(raw));
    window.dispatchEvent(new Event("sessions-updated"));
  };

  const handleDocUpload = async (file) => {
    if (!file) return;
    setLoading(true);
    try {
      const res = await uploadFile(file);
      setAttached({
        type: "doc",
        name: file.name,
        status: res.status,
        chunks: res.num_chunks,
      });
    } catch (err) {
      alert(`Document upload failed: ${err.message}`);
    }
    setLoading(false);
  };

  const handleImageAttach = (file) => {
    if (!file) return;
    const reader = new FileReader();
    reader.onloadend = () => {
      setAttached({
        type: "image",
        name: file.name,
        url: reader.result,      // preview image
        dataUrl: reader.result,  // data:image/png;base64,...
      });
    };
    reader.onerror = () => alert("Failed to read image file.");
    reader.readAsDataURL(file);
  };

  const sendMessage = async (overrideText = null) => {
    const q = (overrideText ?? input).trim();
    const currentAttached = attached;
    if ((!q && !currentAttached) || loading) return;

    const id = ensureSession();

    const imageName =
      currentAttached?.type === "image" ? currentAttached.name : null;
    const imageBase64 =
      currentAttached?.type === "image" ? currentAttached.dataUrl : null;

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
        displayText,
        id,
        language,
        imageName,
        imageBase64
      );
      const done = [
        ...next,
        { role: "bot", text: res.answer, sources: res.sources || [] },
      ];
      setMessages(done);
      saveMessages(id, done);
    } catch (err) {
      const errList = [
        ...next,
        {
          role: "bot",
          text: `Error: ${err?.message || "Error contacting the backend."}`,
        },
      ];
      setMessages(errList);
      saveMessages(id, errList);
    }
    setLoading(false);
  };

  const exportChat = () => {
    const text = messages
      .map(
        (m) =>
          `${m.role === "user" ? "USER" : "AI"}:\n${m.text}\n${
            m.sources?.length
              ? "\nSources:\n" +
                m.sources
                  .map((s, i) => `[${i + 1}] ${s.filename} (page ${s.page})`)
                  .join("\n")
              : ""
          }`
      )
      .join("\n\n------------------------\n\n");

    const blob = new Blob([text || "No chat messages yet."], {
      type: "text/plain;charset=utf-8",
    });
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
          <span>⬆</span>
          <span>Export Chat</span>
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
                <h3 className="text-sm font-semibold text-white mb-1.5">
                  {c.title}
                </h3>
                <p className="text-xs text-slate-400 leading-relaxed pr-2">
                  {c.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="flex-1 overflow-y-auto px-6 py-4">
          <div className="max-w-4xl mx-auto space-y-4">
            {messages.map((m, i) => (
              <div
                key={i}
                className={`flex ${
                  m.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                <div
                  className={`max-w-[82%] rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap border ${
                    m.role === "user"
                      ? "text-white border-transparent"
                      : "bg-[#15181f] text-slate-200 border-white/10"
                  }`}
                  style={m.role === "user" ? { background: theme.accent } : {}}
                >
                  {m.text}
                  {m.sources?.length > 0 && (
                    <div className="mt-3 border-t border-white/10 pt-2 space-y-1.5">
                      {m.sources.map((s, j) => (
                        <div key={j} className="text-xs text-slate-400">
                          <span className="font-semibold text-slate-200">
                            [{j + 1}]
                          </span>{" "}
                          {s.filename} — page {s.page}{" "}
                          <span className="text-slate-500">
                            (score {s.score})
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
            {loading && (
              <div className="text-xs text-slate-400 px-2">Thinking…</div>
            )}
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
                <img
                  src={attached.url}
                  alt=""
                  className="w-8 h-8 rounded object-cover"
                />
              ) : (
                <span>📄</span>
              )}
              <span className="text-slate-200">{attached.name}</span>
              {attached.chunks != null && (
                <span className="text-emerald-400">
                  ({attached.chunks} chunks • {attached.status})
                </span>
              )}
              <button
                onClick={() => setAttached(null)}
                className="text-slate-400 hover:text-white ml-1"
              >
                ✕
              </button>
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
                    onClick={() => {
                      setShowPlus(false);
                      docInputRef.current?.click();
                    }}
                    className="w-full text-left px-3 py-2 rounded-lg hover:bg-white/10 flex items-center gap-2 text-slate-200"
                  >
                    📄 Upload Document (RAG)
                  </button>
                  <button
                    onClick={() => {
                      setShowPlus(false);
                      imgInputRef.current?.click();
                    }}
                    className="w-full text-left px-3 py-2 rounded-lg hover:bg-white/10 flex items-center gap-2 text-slate-200"
                  >
                    🖼 Attach Image
                  </button>
                </div>
              )}

              <input
                ref={docInputRef}
                type="file"
                accept=".pdf,.docx,.txt,.md"
                className="hidden"
                onChange={(e) => {
                  handleDocUpload(e.target.files?.[0]);
                  e.target.value = "";
                }}
              />
              <input
                ref={imgInputRef}
                type="file"
                accept="image/*"
                className="hidden"
                onChange={(e) => {
                  handleImageAttach(e.target.files?.[0]);
                  e.target.value = "";
                }}
              />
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
            <button
              onClick={() => setInput(QUICK_PROMPTS[0])}
              className="flex items-center gap-1.5 hover:text-slate-200"
            >
              <span style={{ color: theme.accent }}>✦</span>
              <span>Saved prompts</span>
            </button>
            <button
              onClick={() => docInputRef.current?.click()}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#14161b] border border-white/10 hover:bg-[#1e222b]"
            >
              <span>📎</span>
              <span>Attach content</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}