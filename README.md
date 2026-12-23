# SecureBase

SecureBase is the NexaCLM Secure Upload Gate prototype. It scans PDFs with a local ClamAV daemon, checks PDF structure and active content, suggests a contract type, and saves accepted PDFs in the signed-in user's repository.

- [Setup, design, and demo checklist](README_UPLOAD_SECURITY.md)
- [Original backend implementation guide](BACKEND_IMPLEMENTATION_GUIDE.md)
- [Original scaffold documentation](PROJECT_DOCUMENTATION.md)

## Sample contracts

PDF fixtures are available in `sample_contracts/`:

- `NDA_Northwind_Labs.pdf` — NDA test document
- `MSA_RiverStone.pdf` — master service agreement test document
- `SOW_Aurora_Pilot.pdf` — statement of work test document
- `Unknown_Annual_Report.pdf` — low-confidence or unknown-type test document
- `Encrypted_Reject_Test.pdf` — encrypted PDF rejection fixture

Upload these from the SecureBase upload page while signed in. The encrypted fixture should be rejected with an encrypted-PDF policy error.
