import { useEffect, useState } from "react";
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
