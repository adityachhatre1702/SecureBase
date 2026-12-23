# Secure Upload Gate

The prototype combines scanning and ingest in one authenticated request. The Django endpoint returns a scan ID and, on success, a repository contract ID. A user can download the original PDF or change its contract type after ingest.

## Run locally

Use Python 3.11 or newer, Node.js, and a running Docker daemon. Start ClamAV with its port bound to loopback and its signatures on a persistent volume.

```sh
docker run -d --name securebase-clamav -p 127.0.0.1:3310:3310 \
  --mount source=securebase-clam-db,target=/var/lib/clamav clamav/clamav:stable
docker logs -f securebase-clamav
```

Wait for clamd to start before uploading. The official image runs FreshClam to update signatures. Keep TCP port 3310 private.

[Official ClamAV Docker setup](https://docs.clamav.net/manual/Installing/Docker.html)

In a backend terminal from the project root:

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

In a frontend terminal from the project root:

```sh
cd frontend
npm ci
npm run dev
```

Open `http://127.0.0.1:5173` and sign in with the Django account. Staff can inspect scan details at `/admin/`. Use the same hostname throughout so the browser sends the session and CSRF cookies.

Django reads settings from the process environment. See [backend/.env.example](backend/.env.example) for defaults and export any values you want to change before starting Django. Raising `UPLOAD_MAX_FILE_MB` also requires checking the clamd stream limit.

## Design

```mermaid
sequenceDiagram
    participant User as React upload page
    participant Gate as Django upload gate
    participant AV as Local ClamAV
    participant PDF as PDF policy and classifier
    participant DB as SQLite
    User->>Gate: POST multipart PDF with session and CSRF token
    Gate->>Gate: Authorize, rate-limit, hash and validate
    Gate->>AV: Stream validated bytes
    AV-->>Gate: Scan result
    Gate->>PDF: Inspect PDF structure if antivirus passes
    alt Upload rejected or scan unavailable
        Gate->>DB: Store audit metadata
        Gate-->>User: Error and scan ID
    else All security checks pass
        Gate->>PDF: Extract up to five pages and classify
        Gate->>DB: Store scan and contract in one transaction
        Gate-->>User: Saved contract and type suggestion
    end
```

Django supplies session authentication, CSRF protection, migrations, and the staff audit screen. ClamAV scans file bytes locally. pypdf parses the PDF and checks the reachable object graph for disallowed features, including JavaScript, Launch actions, attachments, XFA, and rich media. Encrypted and unreadable PDFs are rejected. After both checks pass, the classifier uses the external keyword taxonomy on up to five pages and 50,000 extracted characters. Low-confidence and image-only documents can be saved as unknown. Type overrides update the repository entry and preserve the original audit suggestion.

The default upload policy accepts PDFs up to 25 MB and allows ten upload requests per minute per signed-in user in the local Django process. Scanner errors and scanner disablement fail closed. Turning off `ENABLE_UPLOAD_SECURITY_SCAN` disables new ingest in this standalone app. Existing contracts remain accessible to their owners.

Accepted PDFs and metadata are stored together in SQLite for the prototype. Blocked uploads produce audit records with SHA-256 and verdict, and their bytes are discarded. The user-facing screens omit raw antivirus signatures. The repository lists the latest 100 contracts and the audit panel lists the latest 20 attempts for the signed-in account.

## Demo checklist

- Upload a text PDF with an NDA title and several NDA terms. Confirm the suggestion, repository entry, and PDF download.
- Change the type, reload the repository, and confirm the override persisted. The audit record should retain the detected type.
- Upload an encrypted, corrupt, oversized, or wrong-format file. Confirm the error, the audit record, and no repository entry.
- Run the structural policy fixtures and the mocked antivirus detections with the Django suite. To check ClamAV signatures separately, scan the official EICAR test file directly with the daemon. A plain EICAR file uploaded as a PDF is rejected by format validation.
- Stop the ClamAV container and retry a valid PDF. Confirm the verification error and no repository entry. Restart it with `docker start securebase-clamav`.
- Disable `ENABLE_UPLOAD_SECURITY_SCAN` and restart Django. Confirm the upload control is disabled.

```sh
cd backend
python manage.py test
```

For production, the NexaCLM integration needs its product authentication and authorization model, isolated scanning and parsing workers, an ingress body limit, shared rate limiting, durable document storage, and monitoring. The local prototype has no latency benchmark or production security sign-off.
