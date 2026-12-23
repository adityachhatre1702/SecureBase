import { useEffect, useState } from 'react';
import { api } from '../api';

export default function TypeEditor({ contract, types, onSave }) {
  const [editing, setEditing] = useState(false);
  const [code, setCode] = useState(contract.type);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    setCode(contract.type);
  }, [contract.type]);

  async function save(event) {
    event.preventDefault();
    setSaving(true);
    setError('');
    try {
      const data = await api(`contracts/${contract.id}/type/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ type: code })
      });
      onSave(data.contract);
      setEditing(false);
    } catch (error) {
      setError(error.message);
    } finally {
      setSaving(false);
    }
  }

  if (!editing) {
    return <button className="secondary-button" type="button" onClick={() => setEditing(true)}>Edit type</button>;
  }

  return (
    <form onSubmit={save}>
      <label>
        Document type
        <select value={code} disabled={saving} onChange={(event) => setCode(event.target.value)}>
          {!types.some((type) => type.code === contract.type) && (
            <option value={contract.type} disabled>{contract.display_name}</option>
          )}
          {types.map((type) => <option value={type.code} key={type.code}>{type.display_name}</option>)}
        </select>
      </label>
      <div className="toolbar">
        <button className="secondary-button" disabled={saving || code === contract.type}>Save type</button>
        <button className="ghost-button" type="button" disabled={saving} onClick={() => {
          setCode(contract.type);
          setError('');
          setEditing(false);
        }}>Cancel</button>
      </div>
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
