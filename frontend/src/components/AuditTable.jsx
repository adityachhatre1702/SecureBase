export default function AuditTable({ rows }) {
  return (
    <div className="panel-box">
      <div className="panel-header"><h3>Recent security scans</h3></div>
      {rows.length === 0 ? <p>No scans in your workspace.</p> : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>Scan</th><th>File</th><th>SHA-256</th><th>Verdict</th><th>Engine</th><th>Created</th></tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.scan_id}>
                  <td>{row.scan_id}</td>
                  <td>{row.filename}</td>
                  <td className="scan-hash">{row.sha256}</td>
                  <td><span className={`pill verdict-${row.verdict}`}>{row.verdict}</span></td>
                  <td>{row.engine}</td>
                  <td>{new Date(row.scanned_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
