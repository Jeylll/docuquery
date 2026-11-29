import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import Sources from "./Sources.jsx";

export default function Chat({
  messages, asking, hasDocuments, selectedCount, docCount,
  onAsk, onToggleDocs, onClear,
}) {
  const [text, setText] = useState("");
  const endRef = useRef(null);
  const boxRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, asking]);

  useEffect(() => {
    const el = boxRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 160) + "px";
  }, [text]);

  function submit() {
    const q = text.trim();
    if (!q || asking || !hasDocuments) return;
    setText("");
    onAsk(q);
  }

  function onKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  }

  const scope =
    selectedCount > 0
      ? `Asking ${selectedCount} selected ${selectedCount === 1 ? "document" : "documents"}`
      : docCount > 0
      ? "Asking all documents"
      : "";

  return (
    <main className="panel chat">
      <header className="chat-header">
        <button type="button" className="ghost docs-toggle" onClick={onToggleDocs}>
          Documents
        </button>
        <span className="scope">{scope}</span>
        {messages.length > 0 && (
          <button type="button" className="ghost" onClick={onClear}>
            New chat
          </button>
        )}
      </header>

      <div className="messages">
        {messages.length === 0 && (
          <div className="empty">
            <h2>{hasDocuments ? "Ask your documents anything" : "Start by adding a document"}</h2>
            <p>
              {hasDocuments
                ? "Answers come only from your files, with the page they were found on."
                : "Upload a PDF, Word file, or text file, then ask questions about it."}
            </p>
          </div>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role} ${m.error ? "is-error" : ""}`}>
            <div className="bubble">
              {m.role === "assistant" && !m.error ? (
                <ReactMarkdown>{m.text}</ReactMarkdown>
              ) : (
                <p>{m.text}</p>
              )}
            </div>
            {m.sources?.length > 0 && <Sources sources={m.sources} />}
          </div>
        ))}

        {asking && (
          <div className="msg assistant">
            <div className="bubble typing" aria-label="Thinking">
              <span /><span /><span />
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="composer">
        <textarea
          ref={boxRef}
          rows={1}
          value={text}
          disabled={!hasDocuments}
          placeholder={hasDocuments ? "Ask a question" : "Add a document to start asking"}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={onKeyDown}
          aria-label="Your question"
        />
        <button
          type="button"
          className="send"
          onClick={submit}
          disabled={!text.trim() || asking || !hasDocuments}
        >
          Ask
        </button>
      </div>
    </main>
  );
}