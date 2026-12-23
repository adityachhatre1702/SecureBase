export default function DocumentTypeSuggestion({ code, displayName, confidence, signals, reason, children }) {
  return (
    <div className="type-card">
      <div className="label-row">
        <span className="tag">Suggested type</span>
        <span className="confidence-pip">{Math.round(confidence * 100)}%</span>
      </div>
      <h3>{displayName}</h3>
      <div className="type-code">{code}</div>
      {reason === 'ocr_required' && <p>No extractable text. You can select a type manually.</p>}
      {reason === 'classification_failed' && <p>Text extraction failed. You can select a type manually.</p>}
      {signals.length > 0 && <ul className="signals">{signals.map((signal) => <li key={signal}>{signal}</li>)}</ul>}
      {children}
    </div>
  );
}
