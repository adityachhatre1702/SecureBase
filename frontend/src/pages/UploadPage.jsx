import { useEffect, useState } from 'react';
import { api } from '../api';
import UploadCard from '../components/UploadCard';
import DocumentTypeSuggestion from '../components/DocumentTypeSuggestion';
import TypeEditor from '../components/TypeEditor';
import AuditTable from '../components/AuditTable';

function UploadPage() {
  const [workspace, setWorkspace] = useState(null);
  const [workspaceError, setWorkspaceError] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);
  const [status, setStatus] = useState('idle');
  const [message, setMessage] = useState('Choose a PDF to scan.');
  const [result, setResult] = useState(null);

  async function loadWorkspace() {
    setWorkspaceError('');
    try {
      setWorkspace(await api('workspace/'));
    } catch (error) {
      setWorkspaceError(error.message);
    }
  }

  useEffect(() => { loadWorkspace(); }, []);

  function selectFile(file) {
    setSelectedFile(file);
    setStatus('idle');
    setMessage(file ? 'Ready to scan.' : 'Choose a PDF to scan.');
    setResult(null);
  }

  async function scan() {
    if (!selectedFile || status === 'scanning' || status === 'clean' || !workspace?.enabled) return;
    setStatus('scanning');
    setMessage('Scanning for security threats…');
    setResult(null);
    const form = new FormData();
    form.append('file', selectedFile);
    try {
      const data = await api('security/scan-upload/', { method: 'POST', body: form });
      setResult(data);
      setStatus('clean');
      setMessage(data.message);
    } catch (error) {
      setStatus(error.code === 'THREAT_DETECTED' ? 'threat' : 'error');
      setMessage(error.message);
    }
    await loadWorkspace();
  }

  return (
    <div className="upload-page">
      <section className="hero-panel">
        <h2>Secure upload gate and document type detection</h2>
        {workspace && <div className="policy-summary"><span>PDF · {workspace.max_file_mb} MB max</span></div>}
      </section>

      {workspaceError && (
        <p role="alert">{workspaceError} <button className="secondary-button" onClick={loadWorkspace}>Retry</button></p>
      )}

      <div className="content-grid">
        <div className="left-column">
          <UploadCard
            fileName={selectedFile?.name}
            status={status}
            disabled={!workspace?.enabled}
            maxFileMb={workspace?.max_file_mb}
            onSelect={selectFile}
            onSubmit={scan}
          />
          <div className="panel-box info-box">
            <h3>Scan status</h3>
            <p className="status-message" role="status">{workspace?.enabled === false ? 'Uploads are currently disabled.' : message}</p>
            <p className="muted">Security scanning reduces risk but cannot guarantee a PDF is safe.</p>
          </div>
        </div>

        {result && (
          <aside className="right-column">
            <DocumentTypeSuggestion
              code={result.document_type.code}
              displayName={result.document_type.display_name}
              confidence={result.document_type.confidence}
              signals={result.document_type.signals}
              reason={result.document_type.reason}
            >
              <p>Saved as {result.contract.display_name}</p>
              <TypeEditor
                contract={result.contract}
                types={workspace.types}
                onSave={(contract) => setResult((current) => ({ ...current, contract }))}
              />
            </DocumentTypeSuggestion>
          </aside>
        )}
      </div>

      {workspace && <AuditTable rows={workspace.scans} />}
    </div>
  );
}

export default UploadPage;
