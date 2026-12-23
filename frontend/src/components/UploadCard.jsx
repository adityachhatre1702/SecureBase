import SecurityBadge from './SecurityBadge';

function UploadCard({ fileName, status, disabled, maxFileMb, onSelect, onSubmit }) {
  const scanning = status === 'scanning';
  return (
    <div className="upload-card">
      <div className="card-header">
        <h2>Upload contract</h2>
        <SecurityBadge status={status} />
      </div>

      <label
        className="dropzone"
        htmlFor="contract-upload"
        onDragOver={(event) => event.preventDefault()}
        onDrop={(event) => {
          event.preventDefault();
          if (!scanning && !disabled) {
            event.currentTarget.querySelector('input').value = '';
            onSelect(event.dataTransfer.files[0] || null);
          }
        }}
      >
        <input
          id="contract-upload"
          type="file"
          accept=".pdf,application/pdf"
          disabled={scanning || disabled}
          onChange={(event) => onSelect(event.target.files[0] || null)}
        />
        <div className="dropzone-inner">
          <div className="upload-icon" aria-hidden="true">⇪</div>
          <p>{fileName || 'Drop a PDF here or browse'}</p>
          {maxFileMb && <span>PDF only · {maxFileMb} MB max</span>}
        </div>
      </label>

      <div className="toolbar">
        <button type="button" className="primary-button" disabled={!fileName || scanning || status === 'clean' || disabled} onClick={onSubmit}>
          Run security scan
        </button>
      </div>
    </div>
  );
}

export default UploadCard;
