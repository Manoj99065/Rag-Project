import { useEffect, useState } from "react";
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
