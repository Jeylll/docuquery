import { useCallback, useEffect, useState } from "react";
import { ask, deleteDocument, listDocuments, uploadDocument } from "./api.js";  
import Sidebar from "./components/Sidebar.jsx";
import Chat from "./components/Chat.jsx";

export default function App() {
  const [documents, setDocuments] = useState([]);
  const [selected, setSelected] = useState([]); // empty = ask across all documents
  const [messages, setMessages] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [asking, setAsking] = useState(false);
  const [docError, setDocError] = useState("");
  const [showDocs, setShowDocs] = useState(false); // mobile only

  const refresh = useCallback(async () => {
    try {
      setDocuments(await listDocuments());
      setDocError("");
    } catch (e) {
      setDocError(e.message);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  async function handleUpload(files) {
    setUploading(true);
    setDocError("");
    for (const file of files) {
      try {
        await uploadDocument(file);
      } catch (e) {
        setDocError(`${file.name}: ${e.message}`);
      }
    }
    await refresh();
    setUploading(false);
  }

  async function handleDelete(doc) {
    try {
      await deleteDocument(doc.doc_id);
      setSelected((s) => s.filter((id) => id !== doc.doc_id));
      await refresh();
    } catch (e) {
      setDocError(e.message);
    }
  }

  function toggleSelected(id) {
    setSelected((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]));
  }

  async function handleAsk(question) {
    setMessages((m) => [...m, { role: "user", text: question }]);
    setAsking(true);
    try {
      const { answer, sources } = await ask(question, selected);
      setMessages((m) => [...m, { role: "assistant", text: answer, sources }]);
    } catch (e) {
      setMessages((m) => [...m, { role: "assistant", text: e.message, error: true }]);
    } finally {
      setAsking(false);
    }
  }

  return (
    <div className="app">
      <Sidebar
        documents={documents}
        selected={selected}
        uploading={uploading}
        error={docError}
        open={showDocs}
        onUpload={handleUpload}
        onDelete={handleDelete}
        onToggle={toggleSelected}
        onClearSelection={() => setSelected([])}
      />
      <Chat
        messages={messages}
        asking={asking}
        hasDocuments={documents.length > 0}
        selectedCount={selected.length}
        docCount={documents.length}
        onAsk={handleAsk}
        onToggleDocs={() => setShowDocs((v) => !v)}
        onClear={() => setMessages([])}
      />
    </div>
  );
}