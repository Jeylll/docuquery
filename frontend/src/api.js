const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, options) {
  let res;
  try {
    res = await fetch(BASE + path, options);
  } catch {
    throw new Error("Can't reach the server. Check that the backend is running.");
  }
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") message = body.detail;
      else if (Array.isArray(body.detail) && body.detail[0]?.msg) message = body.detail[0].msg;
    } catch {
      /* body wasn't JSON, keep the generic message */
    }
    throw new Error(message);
  }
  return res.json();
}

export const listDocuments = () => request("/documents");

export const uploadDocument = (file) => {
  const form = new FormData();
  form.append("file", file);
  return request("/documents", { method: "POST", body: form });
};

export const deleteDocument = (id) => request(`/documents/${id}`, { method: "DELETE" });

export const ask = (question, docIds) =>
  request("/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, doc_ids: docIds.length ? docIds : null }),
  });