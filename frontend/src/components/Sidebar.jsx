import { useRef, useState } from "react";

export default function Sidebar({
  documents, selected, uploading, error, open,
  onUpload, onDelete, onToggle, onClearSelection,
}) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  function pick(files) {
    const list = Array.from(files || []);
    if (list.length) onUpload(list);
    if (inputRef.current) inputRef.current.value = "";
  }

  return (
    <aside className={`panel sidebar ${open ? "is-open" : ""}`}>
      <h1 className="brand">DocuQuery</h1>

      <button
        type="button"
        className={`dropzone ${dragging ? "is-dragging" : ""}`}
        disabled={uploading}
        onClick={() => inputRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => { e.preventDefault(); setDragging(false); pick(e.dataTransfer.files); }}
      >
        <span className="dropzone-title">{uploading ? "Uploading…" : "Add documents"}</span>
        <span className="dropzone-hint">Drop files here or click. PDF, DOCX, TXT.</span>
      </button>
      <input
        ref={inputRef}
        type="file"
        multiple
        hidden
        accept=".pdf,.docx,.txt"
        onChange={(e) => pick(e.target.files)}
      />

      {error && <p className="notice" role="alert">{error}</p>}

      <div className="doc-header">
        <span>Your documents</span>
        {selected.length > 0 && (
          <button type="button" className="link" onClick={onClearSelection}>
            Clear selection
          </button>
        )}
      </div>

      {documents.length === 0 ? (
        <p className="muted">Nothing uploaded yet.</p>
      ) : (
        <ul className="doc-list">
          {documents.map((d) => (
            <li key={d.doc_id} className="doc">
              <label className="doc-main">
                <input
                  type="checkbox"
                  checked={selected.includes(d.doc_id)}
                  onChange={() => onToggle(d.doc_id)}
                />
                <span className="doc-name" title={d.file}>{d.file}</span>
              </label>
              <button
                type="button"
                className="icon-btn"
                aria-label={`Remove ${d.file}`}
                title="Remove"
                onClick={() => {
                  if (window.confirm(`Remove "${d.file}"?`)) onDelete(d);
                }}
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}
    </aside>
  );
}