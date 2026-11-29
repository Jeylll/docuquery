export default function Sources({ sources }) {
  return (
    <details className="sources">
      <summary>
        {sources.length} {sources.length === 1 ? "source" : "sources"}
      </summary>
      <ul>
        {sources.map((s, i) => (
          <li key={i}>
            <div className="source-title">
              <span className="source-index">{i + 1}</span>
              <span>{s.file}, page {s.page}</span>
            </div>
            <p className="source-snippet">{s.snippet}</p>
          </li>
        ))}
      </ul>
    </details>
  );
}