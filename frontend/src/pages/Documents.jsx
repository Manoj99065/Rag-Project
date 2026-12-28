import { useEffect, useRef, useState } from "react";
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
