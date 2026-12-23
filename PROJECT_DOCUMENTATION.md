# SecureBase Project Documentation

This document explains the generated project structure and each file in detail. The project is a prototype for the NexaCLM Secure Upload Gate and document type detection workflow.

## 1. Project purpose

SecureBase is designed to demonstrate a CLM upload flow that does the following before a contract is accepted into the repository:

- validates file type and size
- checks for malware or harmful content
- rejects dangerous PDFs or suspicious files
- detects likely document type (NDA, MSA, SOW, etc.)
- logs scan events for audit review

The frontend is implemented as a React + Vite app using JavaScript only. The backend is a Django project skeleton that is intentionally left empty so the user can implement their own logic later.

---

## 2. High-level architecture

The prototype is split into two main areas:

- Frontend: user upload experience, contract dashboard, scan outcomes, and document-type suggestion UI
- Backend: Django project shell for future upload APIs, authentication, database models, scanning modules, and persistence

The frontend simulates the expected workflow described in the requirements document without calling a real backend service.

---

## 3. Project structure

```text
SecureBase/
├── README.md
├── PROJECT_DOCUMENTATION.md
├── .gitignore
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── manage.py
│   ├── apps/
│   │   └── __init__.py
│   └── securebase_backend/
│       ├── __init__.py
│       ├── settings.py
│       ├── urls.py
│       ├── asgi.py
│       └── wsgi.py
└── frontend/
    ├── .env.example
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── public/
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── index.css
        ├── components/
        │   ├── AuditTable.jsx
        │   ├── DocumentTypeSuggestion.jsx
        │   ├── SecurityBadge.jsx
        │   └── UploadCard.jsx
        ├── data/
        │   └── mockData.js
        └── pages/
            ├── DashboardPage.jsx
            └── UploadPage.jsx
```

---

## 4. Root-level files

### [README.md](README.md)

Purpose:
- acts as the main project introduction
- tells the user how to install and run both the frontend and backend
- explains that the backend is intentionally left for custom implementation

Important characteristics:
- It explains the project as a prototype for the secure upload gate
- It clearly distinguishes between the frontend demo and the placeholder backend
- It helps a new engineer find the right commands quickly

### [.gitignore](.gitignore)

Purpose:
- prevents generated files and local environment artifacts from being committed
- keeps the repo clean for Node, Vite, Python, and VS Code state

Included ignores:
- frontend/node_modules/
- frontend/dist/
- frontend/.vite/
- backend/.venv/
- Python bytecode files
- editor metadata and logs

---

## 5. Frontend file-by-file explanation

### [frontend/package.json](frontend/package.json)

Purpose:
- defines the React app configuration
- declares the dependencies and scripts used to run and build the frontend

Key details:
- `name`: project package identifier
- `private`: true prevents accidental publishing to npm
- `type`: module enables ESM support
- scripts:
  - `dev`: starts the Vite development server
  - `build`: creates a production build for deployment
  - `preview`: serves the production bundle locally
- dependencies:
  - `react` and `react-dom` power the UI
  - `react-router-dom` enables navigation between upload and dashboard screens
- devDependencies:
  - `vite` and the React plugin are used for the frontend toolchain

### [frontend/vite.config.js](frontend/vite.config.js)

Purpose:
- configures the Vite build and dev server

Key details:
- `plugins: [react()]` ensures React compatibility during builds
- `server.port = 5173` sets the default local port
- `host: '0.0.0.0'` allows access from the local environment and containers if needed

### [frontend/index.html](frontend/index.html)

Purpose:
- is the HTML entry point for the frontend application
- provides the main root element that React mounts into

Key details:
- includes the app metadata and page title
- loads the JavaScript entry from `src/main.jsx`
- sets the browser title to `SecureBase | NexaCLM`

### [frontend/src/main.jsx](frontend/src/main.jsx)

Purpose:
- bootstraps the React app into the browser
- imports the main application component and global CSS

Key details:
- `ReactDOM.createRoot(document.getElementById('root'))` mounts the app in the root HTML element
- `React.StrictMode` is used to run safe double-checking in development mode
- it imports `./index.css` to apply the styling across the app

### [frontend/src/App.jsx](frontend/src/App.jsx)

Purpose:
- sets the overall app shell
- defines the top navigation and route structure

Key details:
- Uses `BrowserRouter` so the app can switch between pages
- Top bar contains the brand and navigation links
- Navigation includes:
  - Upload Gate screen
  - Repository dashboard screen
- `Routes` define the page mapping:
  - `/` -> Upload page
  - `/dashboard` -> Dashboard page

This file provides the outer frame for the application and is the central route host.

### [frontend/src/data/mockData.js](frontend/src/data/mockData.js)

Purpose:
- stores mock data used by the prototype UI
- simulates upload audit records and repository documents

Key contents:
- `uploadAuditRows`: sample scan events showing clean, malicious, and error results
- `repositoryContracts`: example contract inventory rows
- `policyConfig`: a sample policy object with max file size, allowed extension, and fail-closed behavior

Why it matters:
- It gives the demo real-looking data without needing a backend
- It reflects the security requirement that scan results and metadata are stored in logs or a DB table

### [frontend/src/components/SecurityBadge.jsx](frontend/src/components/SecurityBadge.jsx)

Purpose:
- displays status badges such as Verified, Scanning, Blocked, or Scan error

Key details:
- it maps status values to visual states
- `STATUS_MAP` contains styling and text for:
  - clean
  - scanning
  - threat
  - error
- The component returns a span with CSS class names used by the global stylesheet

This component keeps the UI consistent and encodes the visual semantics of a scan result.

### [frontend/src/components/DocumentTypeSuggestion.jsx](frontend/src/components/DocumentTypeSuggestion.jsx)

Purpose:
- visualizes suggested document classification after scanning

Key details:
- receives `code`, `displayName`, `confidence`, `method`, and `signals`
- displays a badge with confidence percentage
- shows the normalized code (for example, `NDA`)
- renders signals such as keywords used to detect the file type
- includes an Edit type action button to reflect user override capability

This matches the requirements document’s requirement that the document type can be suggested and then confirmed or changed by the user.

### [frontend/src/components/UploadCard.jsx](frontend/src/components/UploadCard.jsx)

Purpose:
- contains the main upload panel
- lets the user pick a file and start the scan workflow

Key details:
- uses a hidden file input inside a styled dropzone
- shows the file name once selected
- includes a call-to-action button named `Run security scan`
- uses `SecurityBadge` to show scan status

This is the central UI element for the main upload gate feature.

### [frontend/src/components/AuditTable.jsx](frontend/src/components/AuditTable.jsx)

Purpose:
- displays a tabular audit log of recent upload scan attempts

Key details:
- maps rows to table columns:
  - Scan ID
  - User
  - Verdict
  - Threat
  - Engine
  - Created time
- verdict styling is handled by CSS classes such as `verdict-clean` and `verdict-malicious`

This is aligned with the requirement that security scan events be logged with user, file hash, verdict, timestamps, and engine details.

### [frontend/src/pages/UploadPage.jsx](frontend/src/pages/UploadPage.jsx)

Purpose:
- is the main upload prototype page
- contains the upload logic and mock scan behavior

Key details:
- maintains the selected file and current scan status in React state
- provides a mock `detectResultFromFile` function that simulates:
  - clean NDA upload
  - MSA upload
  - malicious EICAR sample or JavaScript PDF case
- updates the UI to show scan results and document-type suggestion after a short delay
- includes a sample list of prototype test cases

This page is the heart of the prototype. It demonstrates the required upload workflow even though the real backend is not implemented yet.

### [frontend/src/pages/DashboardPage.jsx](frontend/src/pages/DashboardPage.jsx)

Purpose:
- renders the repository / contract inventory page
- shows example contracts and scan status card elements

Key details:
- uses `repositoryContracts` from mock data
- renders each contract as a card with owner, type, and status
- includes a `SecurityBadge` for each record to suggest whether it is verified or requires attention
- includes the same audit table component as the upload page

This page models the post-upload repository view of the product.

### [frontend/src/index.css](frontend/src/index.css)

Purpose:
- contains the full styling for the prototype UI
- provides the design language for cards, badges, tables, hero sections, and layout

Key sections:
- color variables for status states
- global layout and typography rules
- card, panel, table, and button styling
- media queries for responsive layouts
- specific classes for security badges and verdict colors

This file is the visual system behind the prototype and is responsible for the polished UI feel.

### [frontend/.env.example](frontend/.env.example)

Purpose:
- documents a frontend environment variable pattern
- shows that the app expects a base URL for the API backend

Example:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

This is useful when the real backend is implemented later.

---

## 6. Backend file-by-file explanation

### [backend/requirements.txt](backend/requirements.txt)

Purpose:
- lists the Python package dependency for the Django project

Current content:

```text
Django>=5.0,<5.2
# Add your project dependencies here.
```

This file is intentionally minimal because the backend is a shell only. The project owner can add dependencies like:
- Django REST Framework
- psycopg2 or sqlite drivers
- PyMuPDF or pypdf
- ClamAV client modules
- file processing utilities

### [backend/manage.py](backend/manage.py)

Purpose:
- standard Django management entry point
- allows running migrations, starting the dev server, and later custom commands

Key details:
- it sets the default Django settings module
- it imports `execute_from_command_line` from Django
- it is the main command used to run the backend locally

### [backend/securebase_backend/settings.py](backend/securebase_backend/settings.py)

Purpose:
- configures the Django application
- defines settings such as installed apps, middleware, database, and timezone

Key details:
- `BASE_DIR` determines the project root
- `SECRET_KEY` is set to a placeholder for prototype use
- `DEBUG = True` is intentionally enabled for development
- `ALLOWED_HOSTS = ['*']` is not production-safe but okay for prototype speed
- installed apps are the default Django apps
- database is configured for SQLite for simplicity
- static files URL is set to `static/`

Important note:
- This is a placeholder configuration, not production-hardened settings
- A real implementation should later move secret settings into environment variables

### [backend/securebase_backend/urls.py](backend/securebase_backend/urls.py)

Purpose:
- defines the root URL routing for the Django app

Current content:
- admin page route is included
- no upload API routes have been configured yet

This file intentionally leaves the backend empty, as requested.

### [backend/securebase_backend/wsgi.py](backend/securebase_backend/wsgi.py)

Purpose:
- WSGI app entry point for production-style deployment

This is the standard Django interface for web server integrations.

### [backend/securebase_backend/asgi.py](backend/securebase_backend/asgi.py)

Purpose:
- ASGI entry point for async-capable deployment setups

This is standard for future implementations that may use Django Channels or async server integrations.

### [backend/securebase_backend/__init__.py](backend/securebase_backend/__init__.py)

Purpose:
- marks the package as a Python module
- acts as a placeholder for future backend code

### [backend/apps/__init__.py](backend/apps/__init__.py)

Purpose:
- marks the `apps` folder as a Python package
- provides a clean place for future app modules such as uploads, security scans, or contracts

### [backend/.env.example](backend/.env.example)

Purpose:
- provides environment examples for secret configuration

Includes placeholders for:
- DJANGO secret key
- debug setting
- allowed hosts
- future upload settings

This is a good starting point when productionizing the backend.

---

## 7. Implementation notes and design decisions

### Why the frontend uses mock behavior

The requirements document describes a real security gate, but the project as generated is intentionally a prototype UI. The frontend simulates scan behavior using file names to produce different outcomes:

- clean NDA file -> accepted, suggested NDA
- MSA file -> accepted with MSA type suggestion
- infected/EICAR file -> blocked
- script-based PDF -> blocked due to JavaScript policy

This is intentionally not production logic, but it demonstrates the expected UX and rules clearly.

### Why the backend is empty

The user explicitly requested that the backend remain empty and ready for custom implementation. That means:

- there are no upload endpoints yet
- no database models yet
- no security scanning logic yet
- no file validation code yet

This matches the requirement to leave backend implementation for the developer to add later.

### Why this matches the requirements document

The generated UI reflects the required prototype features:

- scan status states
- blocked uploads
- file validation flow
- document-type detection card
- audit log / security table
- fail-closed style design language

---

## 8. Prototype workflow represented in the app

The frontend simulates the following logic:

1. User selects a document.
2. App marks state as scanning.
3. File name is checked against sample scenarios.
4. Threats are flagged or approved.
5. A document type is suggested.
6. Result is displayed in the UI.
7. Audit log shows the scan record.

This matches the intended user experience from the original requirements document.

---

## 9. What the project is not yet doing

This scaffold does not provide:

- Django upload API integration
- actual ClamAV or malware scanning
- real PDF parsing
- real file validation against magic bytes
- persistence to database or blob storage
- proper authentication
- user management or roles
- secure deployment configuration

These are intentionally left for the next implementation phase.

---

## 10. Recommended next steps

1. Implement the backend upload endpoint and security-gate service.
2. Add file validators for extension, size, magic bytes, and hash computation.
3. Integrate ClamAV or a mock scanner interface for the scan engine.
4. Build the PDF policy checker for JavaScript and embedded executable detection.
5. Add document type heuristic rules using text extraction and keyword matching.
6. Connect the frontend to the backend API once the service layer exists.
7. Add tests for valid files, malicious files, oversized files, and corrupted PDFs.

---

## 11. Summary

This project is a practical prototype scaffold for the Secure Upload Gate requirements described in the document. It gives the team a clean foundation for:

- frontend demo flow
- upload UX
- document-type detection presentation
- audit display
- later backend security implementation

The current repo is intentionally structured to be easy to extend without locking the project into a final production design.
