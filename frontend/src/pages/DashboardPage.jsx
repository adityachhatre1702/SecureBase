import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, downloadContract } from '../api';
import AuditTable from '../components/AuditTable';
import SecurityBadge from '../components/SecurityBadge';
import TypeEditor from '../components/TypeEditor';

function DashboardPage() {
  const [workspace, setWorkspace] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    api('workspace/').then(setWorkspace).catch((error) => setError(error.message));
  }, []);

  function updateContract(updated) {
    setWorkspace((current) => ({
      ...current,
      contracts: current.contracts.map((contract) => contract.id === updated.id ? updated : contract)
    }));
  }

  return (
    <div className="dashboard-page">
      <section className="hero-panel compact">
        <h2>Contract inventory</h2>
        <Link to="/" className="primary-button small-button">Add contract</Link>
      </section>
      {error && <p role="alert">{error}</p>}
      {!workspace && !error && <p role="status">Loading repository…</p>}
      {workspace?.contracts.length === 0 && <p>No contracts have been uploaded in your workspace.</p>}

      {workspace && (
        <>
          <div className="contract-grid">
            {workspace.contracts.map((contract) => (
              <article key={contract.id} className="contract-card">
                <div className="card-header compact-header">
                  <div>
                    <p className="eyebrow">{contract.display_name}</p>
                    <h3>{contract.filename}</h3>
                  </div>
                  <SecurityBadge status="clean" />
                </div>
                <p>
                  <button
                    type="button"
                    className="secondary-button"
                    onClick={() => downloadContract(contract.id, contract.filename).catch((downloadError) => setError(downloadError.message))}
                  >
                    Download PDF
                  </button>
                </p>
                <TypeEditor contract={contract} types={workspace.types} onSave={updateContract} />
              </article>
            ))}
          </div>
          <AuditTable rows={workspace.scans} />
        </>
      )}
    </div>
  );
}

export default DashboardPage;
