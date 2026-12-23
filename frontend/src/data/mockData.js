export const uploadAuditRows = [
  {
    id: 'scan-1021',
    user: 'nina.kim@company.com',
    sha256: 'a4d9c2b8d6f2e8a1b3ca9870d4f5a6b1c8d9e7f0a1b2d3e4f5a6b7c8d9e0f1',
    verdict: 'clean',
    threatName: null,
    policyFlags: [],
    engine: 'clamav',
    createdAt: '2026-09-22T10:32:00Z'
  },
  {
    id: 'scan-1022',
    user: 'sam.ramos@company.com',
    sha256: 'f1d2e9c7a8bc3d1e4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6',
    verdict: 'malicious',
    threatName: 'Eicar-Test-Signature',
    policyFlags: ['javascript'],
    engine: 'clamav',
    createdAt: '2026-09-22T11:15:00Z'
  },
  {
    id: 'scan-1023',
    user: 'marian.lee@company.com',
    sha256: 'bbcc11223344556677889900aabbccddeeff00112233445566778899aabbccdd',
    verdict: 'error',
    threatName: null,
    policyFlags: ['timeout'],
    engine: 'clamav',
    createdAt: '2026-09-22T13:02:00Z'
  }
];

export const repositoryContracts = [
  {
    id: 'ctr-001',
    title: 'NDA - Northwind Labs',
    type: 'NDA',
    owner: 'Legal Ops',
    status: 'Clean',
    security: 'verified'
  },
  {
    id: 'ctr-002',
    title: 'MSA - RiverStone',
    type: 'MSA',
    owner: 'Procurement',
    status: 'Clean',
    security: 'verified'
  },
  {
    id: 'ctr-003',
    title: 'SOW - Aurora Pilot',
    type: 'SOW',
    owner: 'Program Team',
    status: 'Pending review',
    security: 'warning'
  }
];

export const policyConfig = {
  maxFileMb: 25,
  allowedExtensions: ['pdf'],
  failClosed: true,
  blockJavaScript: true,
  blockEmbeddedExecutables: true,
  allowEncryptedPdf: false
};
