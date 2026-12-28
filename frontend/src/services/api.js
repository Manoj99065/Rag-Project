const API =
    import.meta.env.VITE_API_URL || "http://localhost:8000";

async function handle(res, label) {
    if (!res.ok) {
        const text = await res.text().catch(() => "");
        throw new Error(`${label} failed (${res.status}): ${text}`);
    }
    return res.json();
}

export async function uploadFile(file) {
    const fd = new FormData();
    fd.append("file", file);
    const r = await fetch(`${API}/upload`, { method: "POST", body: fd });
    return handle(r, "Upload");
}

export async function getDocuments() {
    const r = await fetch(`${API}/documents`);
    return handle(r, "Load documents");
}

export async function deleteDocument(id) {
    const r = await fetch(`${API}/documents/${id}`, { method: "DELETE" });
    return handle(r, "Delete");
}

export async function askQuestion(
    question,
    sessionId = "default",
    language = "English",
    imageName = null,
    imageBase64 = null
) {
    const r = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            question,
            session_id: sessionId,
            language,
            image_name: imageName,
            image_base64: imageBase64,
        }),
    });

    if (!r.ok) {
        const text = await r.text().catch(() => "");
        throw new Error(`${r.status}: ${text}`);
    }
    return r.json();
}

export async function getHistory(sessionId = "default") {
    const r = await fetch(
        `${API}/history?session_id=${encodeURIComponent(sessionId)}`
    );
    return handle(r, "History");
}