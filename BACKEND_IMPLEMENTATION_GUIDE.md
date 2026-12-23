# SecureBase Backend Implementation Guide

This guide explains what to build in the Django backend for the Secure Upload Gate and document type detection feature. It is written for a complete beginner and focuses on practical steps, concepts, and implementation order.

## 1. What this backend is supposed to do

The backend will eventually handle the secure upload workflow for NexaCLM:

1. Receive a file from the frontend
2. Validate the file type, size, and format
3. Compute a file hash
4. Run a malware or harmful-content scan
5. Block malicious or suspicious PDFs
6. Detect document type when the file is clean
7. Save accepted files to storage and metadata records
8. Log scan results for audit and traceability

This is the core logic behind the “Secure Upload Gate.”

---

## 2. Why Django is a good fit

Django is a Python web framework that helps you build backend features quickly. It gives you:

- a clean project structure
- built-in admin interface
- database ORM
- URL routing
- forms and request handling
- authentication support
- a simple way to build REST APIs

For this project, Django is useful because the backend will need to accept file uploads, interact with a database, and eventually integrate with scanning libraries.

---

## 3. The backend architecture you should build

A simple backend design for this project is:

- API endpoint: receives uploaded file
- File validation service: checks file name, extension, size, and magic bytes
- Security scan service: runs AV or PDF policy checks
- Document type detector: classifies contract type
- Database models: stores scan logs and contract metadata
- Storage layer: saves clean files to blob or local storage
- Audit log: stores scan events and results

The backend should be designed so that a file is accepted only after all checks pass.

---

## 4. Beginner-friendly concept map

### 4.1 Project structure

A Django project usually looks like this:

```text
backend/
├── manage.py
├── securebase_backend/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── apps/
│   └── uploads/
│       ├── __init__.py
│       ├── admin.py
│       ├── apps.py
│       ├── models.py
│       ├── views.py
│       ├── urls.py
│       ├── serializers.py
│       └── services/
│           ├── file_validator.py
│           ├── malware_scanner.py
│           ├── pdf_policy_checker.py
│           └── document_type_detector.py
└── requirements.txt
```

This is the recommended structure for your implementation.

### 4.2 Django app

A Django app is a self-contained module inside the project. For example:

- `uploads` app: handles uploaded contracts
- `security` app: handles scan results and policy checks
- `documents` app: handles document metadata and type classification

For a beginner, start with one app named `uploads` and keep the logic organized by creating service files inside it.

### 4.3 Model

A model is the Python class that maps to a database table.

Example concept:

```python
class FileSecurityScan(models.Model):
    user_id = models.CharField(max_length=255)
    sha256 = models.CharField(max_length=64)
    verdict = models.CharField(max_length=32)
    threat_name = models.CharField(max_length=255, null=True, blank=True)
    engine = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)
```

This tells Django to create a database table called `FileSecurityScan` with the given fields.

### 4.4 View

A view is where the backend responds to HTTP requests. In Django, views receive incoming requests like file upload requests.

Example concept:

```python
from django.http import JsonResponse

def scan_upload(request):
    return JsonResponse({"status": "ok"})
```

The view is the place where you parse the uploaded file, call validation and scanning services, and return a response.

### 4.5 URL route

A URL route connects a URL path to a Django view.

Example concept:

```python
from django.urls import path
from .views import scan_upload

urlpatterns = [
    path('api/upload/scan/', scan_upload, name='scan_upload'),
]
```

This means the browser or frontend can call a route such as:

`POST /api/upload/scan/`

### 4.6 Serializer (optional but helpful)

A serializer transforms Python objects into JSON and validates incoming payloads.

For file uploads, you may not need a serializer for the first version, but it can be useful when using Django REST Framework.

---

## 5. Step-by-step implementation plan

## Step 1: Set up the Django app structure

Create a new app named `uploads` inside the backend project.

```bash
cd backend
python manage.py startapp uploads
```

Then register the app in `settings.py`:

```python
INSTALLED_APPS = [
    # default apps
    'uploads',
]
```

This tells Django that the app exists and should be included in migrations and project configuration.

## Step 2: Create a database model for scan results

Create a model for the security scan log.

Example model fields:

- `id`
- `user_id`
- `file_name`
- `sha256`
- `verdict`
- `threat_name`
- `engine`
- `engine_version`
- `policy_flags`
- `created_at`

This model will hold the results of every upload attempt, even blocked ones.

After creating the model, run:

```bash
python manage.py makemigrations
python manage.py migrate
```

## Step 3: Create the upload endpoint

The frontend will likely send a file upload to a route such as:

```text
POST /api/v1/security/scan-upload/
```

The backend must accept multipart form data and read the uploaded file.

Example pseudo-code:

```python
def scan_upload(request):
    file = request.FILES.get('file')
    if not file:
        return JsonResponse({'error': 'No file uploaded'}, status=400)

    content = file.read()
    return JsonResponse({'message': 'File received'})
```

In real code, this is where you call validation and security checks.

## Step 4: Add validation logic

Create a service file called `file_validator.py`.

This service should do the following:

- ensure file extension is allowed
- reject empty files
- enforce max size
- check magic bytes for PDF or DOCX
- compute SHA-256 for the file

Example validation concepts:

```python
import hashlib


def compute_sha256(content):
    return hashlib.sha256(content).hexdigest()
```

For PDFs, a valid file should start with `%PDF` bytes.

If a file has a `.pdf` extension but the bytes do not look like a PDF, reject it.

This helps prevent MIME spoofing.

## Step 5: Add a malware scanner service

Create a service file called `malware_scanner.py`.

This service should interface with ClamAV or a mock scanner in the prototype.

Pseudo-code:

```python
class MalwareScanner:
    def scan(self, content, filename):
        # placeholder for real scanner integration
        return {
            'verdict': 'clean',
            'threat_name': None,
            'engine': 'clamav',
            'engine_version': 'prototype'
        }
```

In production, this would call something like:

- `clamd` via a local scanner service
- a cloud AV engine
- or a pluggable abstraction layer

## Step 6: Add PDF harmful-content checks

Create a `pdf_policy_checker.py` file.

PDF-specific checks should detect:

- JavaScript inside the PDF
- `/JS` or `/JavaScript` patterns
- embedded executable files
- launch actions or dangerous actions
- encrypted or password-protected PDFs
- corrupt PDFs

You can implement this with a PDF parsing library such as:

- PyMuPDF
- pypdf
- pikepdf

At the prototype stage, you can simply scan raw PDF bytes for suspicious patterns before a full library parser is added.

Example suspicious patterns:

```python
suspicious_tokens = [' /JS ', '/JavaScript', 'Launch', 'EmbeddedFile']
```

If a suspicious token is found, block the file.

## Step 7: Add document type detection

Create `document_type_detector.py`.

This is the service that classifies the document.

Example logic:

- extract text from the first few pages
- convert to lowercase
- compare keywords against a dictionary
- score known document types such as:
  - NDA
  - MSA
  - SOW
  - Employment Agreement
- output the best match with a confidence score

Example rules:

```python
rules = {
    'nda': ['non-disclosure', 'confidential information', 'receiving party'],
    'msa': ['master service agreement', 'services', 'statement of work'],
    'sow': ['statement of work', 'deliverables', 'acceptance criteria'],
}
```

A beginner-friendly approach is to use keyword scoring instead of a machine learning model.

**Important:** run type detection only when the security check passes.

## Step 8: Add a clean file save flow

Only after the file is clean should the backend save it.

The save flow usually includes:

- store blob or file in local directory or cloud storage
- create a database record with metadata
- store a scan result record
- set a repository status as active

At the prototype stage, you can save the document to a local uploads folder instead of Azure blob storage.

Example local save:

```python
from django.core.files.storage import default_storage

path = default_storage.save(file.name, file)
```

## Step 9: Implement audit logging

The requirements demand log records including:

- user ID
- org ID if present
- file hash
- verdict
- timestamps
- scanner name
- detected type

This should be persisted in a database model named something like:

`FileSecurityScan`

This is essential for compliance and operational visibility.

## Step 10: Connect the frontend to backend

Once the backend routes and logic are ready, the frontend should call the API using fetch or axios.

Example concept:

```js
const formData = new FormData();
formData.append('file', file);

fetch('http://localhost:8000/api/v1/security/scan-upload/', {
  method: 'POST',
  body: formData,
})
```

The frontend then uses the backend response to show:

- clean result
- blocked result
- error result
- suggested type

---

## 6. Important Django concepts for beginners

### Model

A model defines the database structure. Think of it as a table blueprint.

### Migration

A migration is a file generated by Django to create database tables from model definitions.

### View

A view handles HTTP requests and returns HTTP responses.

### URLconf

URL routing tells Django which view should handle which URL.

### Request object

The request object is the incoming user request. It contains data like headers, body, query string, and uploaded files.

### Response object

The response object is what the user receives back. This can be JSON, HTML, redirect, or error message.

### ORM

The Django ORM lets you interact with the database using Python code instead of writing raw SQL.

### Form and FileField

Django supports forms and file handling. For beginners, it’s often easiest to work with `request.FILES` directly rather than building a complicated form object.

---

## 7. Beginner implementation roadmap

### Phase 1: basic upload acceptance

- create app
- create model
- create upload view
- test file upload with Postman or browser

### Phase 2: validation

- reject empty files
- enforce max size
- validate extension and magic bytes
- compute SHA256

### Phase 3: security scan integration

- connect a mock scanner
- then connect ClamAV or cloud AV
- log verdict to database

### Phase 4: PDF policy checks

- scan for JavaScript patterns
- detect embeds and suspicious actions
- reject encrypted files

### Phase 5: document type detection

- extract text
- keyword matching
- confidence output
- user override support

### Phase 6: clean storage and repository integration

- save accepted file
- create metadata record
- route to the contract repository

---

## 8. Good beginner practices

- Keep each feature in its own service file
- Do not put all logic inside the view
- Prefer small functions and domain-specific modules
- Log everything important
- Fail closed on security risk
- Validate before saving anything
- Use environment variables for secrets and config

---

## 9. Recommended file names for your implementation

Here is a clean beginner-friendly structure:

```text
uploads/
├── models.py
├── views.py
├── urls.py
├── services/
│   ├── file_validator.py
│   ├── malware_scanner.py
│   ├── pdf_policy_checker.py
│   └── document_type_detector.py
├── admin.py
├── apps.py
└── tests.py
```

This keeps the code organized and easier to understand.

---

## 10. Example of what the backend flow should look like

```text
Frontend uploads file
        ↓
View receives request
        ↓
FileValidator checks extension / size / magic bytes / hash
        ↓
MalwareScanner checks for infection
        ↓
PDFPolicyChecker checks suspicious PDF content
        ↓
If unsafe → reject and log
        ↓
If clean → type detector suggests contract type
        ↓
Save file and metadata
        ↓
Return success response to frontend
```

---

## 11. Common beginner mistakes to avoid

- saving files before validation
- skipping file hash computation
- trusting filename only
- not checking PDF structure
- keeping dangerous logic in a single giant view
- exposing raw scanner details to the user
- forgetting to log blocked uploads

---

## 12. Suggested first tasks for you

1. Create the `uploads` app
2. Add the `FileSecurityScan` model
3. Create the route for upload scan
4. Accept a file and print its name in the terminal
5. Validate file size and extension
6. Compute SHA256
7. Add a mock scanner response
8. Add a mock document type suggestion
9. Return JSON response to frontend
10. Add tests later

---

## 13. Summary

The backend should act as a security gate before any contract is saved. It must validate the file, scan it for malicious behavior, detect suspicious PDF content, classify the contract type, and log everything for audit.

For a beginner, the easiest way to implement this is to build the backend in small steps:

- upload endpoint
- validation
- logging
- mock scan
- PDF checks
- type detection
- final storage

Once those pieces exist, you can replace mock logic with real ClamAV or PDF parsing libraries.
