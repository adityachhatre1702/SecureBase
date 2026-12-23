const STATUS_MAP = {
  idle: { label: 'Ready', tone: 'info' },
  clean: { label: 'Verified', tone: 'success' },
  scanning: { label: 'Scanning', tone: 'info' },
  threat: { label: 'Blocked', tone: 'danger' },
  error: { label: 'Scan error', tone: 'warning' }
};

function SecurityBadge({ status = 'idle' }) {
  const meta = STATUS_MAP[status] || STATUS_MAP.idle;

  return <span className={`security-badge ${meta.tone}`}>{meta.label}</span>;
}

export default SecurityBadge;
