# Atlas Warehouse Management System

A full-stack Warehouse Management System built using **React, TypeScript, Django REST Framework, and PostgreSQL**. The application provides warehouse inventory management, pallet loading and unloading, role-based access control, shuttle monitoring, and historical warehouse analytics.

Developed as part of the IIT Bombay Full-Stack Software Engineer technical assessment.

---

## 1. Project Overview

Atlas Warehouse Management System simulates a warehouse operating on a 5×5 grid containing 25 locations.

- **A1:** Dedicated pallet transfer point.
- **B1–E5 and A2–A5:** 24 storage locations.
- Each storage location can hold one pallet.
- Pallet loading and unloading operations are processed immediately.
- Warehouse inventory and user information are stored persistently in the backend database.

The application provides a responsive interface for warehouse operators, auditors, and administrators.

## 2. Live Application

| Component | Deployment |
|---|---|
| Frontend | [Open Warehouse Management UI](https://iitb-warehouse-management-ui.onrender.com) |
| Backend API | [Open Django REST API](https://iit-b-warehouse-management-api.onrender.com) |
| API Health Check | [Check API Status](https://iit-b-warehouse-management-api.onrender.com/health/) |
| UI GitHub Repository | [IIT-B Warehouse Management UI](https://github.com/Magicalmutezzzzz/IIT-B-warehouse-management-ui) |
| API GitHub Repository | [IIT-B Warehouse Management API](https://github.com/Magicalmutezzzzz/IIT-B-warehouse-management-api) |
| API Setup Documentation | [Backend README](https://github.com/Magicalmutezzzzz/IIT-B-warehouse-management-api/blob/main/README.md) |

**Browser Login URL:**  
https://iitb-warehouse-management-ui.onrender.com

The API health endpoint is publicly accessible and does not require authentication.

## 3. Technology Stack

### Frontend
- React
- TypeScript
- Vite
- CSS / UI components
- Playwright
- REST API integration

### Backend
- Python
- Django
- Django REST Framework
- PostgreSQL (hosted database)
- SQLite (local evaluation)
- Token/session authentication as implemented by the backend

### Deployment
- Render Static Site (frontend)
- Render Web Service (backend)
- Render PostgreSQL

## 4. User Roles and Permissions

The application implements three primary roles with backend-enforced access restrictions.

| Feature | Admin | Auditor | Technician |
|---|:---:|:---:|:---:|
| View warehouse map | ✓ | ✓ | ✓ |
| View pallet details | ✓ | ✓ | ✓ |
| View shuttle status | ✓ | ✓ | ✓ |
| Load pallets | ✓ | ✗ | ✓ |
| Unload pallets | ✓ | ✗ | ✓ |
| View auditor dashboard | ✓ | ✓ | ✗ |
| View occupancy statistics | ✓ | ✓ | ✗ |
| Manage user accounts | ✓ | ✗ | ✗ |
| Assign user roles | ✓ | ✗ | ✗ |

### Admin
- Access all application features.
- Create and manage user accounts.
- Assign auditor and technician roles.
- Set or reset user passwords.
- Remove user access.

### Auditor
- Inspect warehouse occupancy.
- View pallet placement and details.
- Access current warehouse statistics.
- Review historical occupancy information.
- Operate in read-only mode.

### Technician
- Perform pallet loading operations.
- Perform pallet unloading operations.
- Inspect warehouse locations and pallet information.
- Monitor shuttle status.

## 5. Core Features

### 5.1 Warehouse Grid

- Interactive 5×5 warehouse floor.
- Clearly identified transfer point A1.
- Green indicators for free storage locations.
- Red indicators for occupied storage locations.
- Textual occupancy indicators for accessibility.
- Pallet details displayed when selecting occupied locations.

### 5.2 Pallet Loading

Technicians and administrators can load pallets by providing:

- Pallet number.
- Barcode.
- Product/item name.
- Quantity.
- Destination storage location.

The system validates the selected destination and updates warehouse inventory following a successful operation.

### 5.3 Pallet Unloading

- Select an occupied storage location.
- Initiate the unloading operation.
- Return the pallet to the transfer point.
- Remove the pallet from warehouse stock.
- Update the warehouse map and inventory.

### 5.4 Shuttle Monitoring

The shuttle status page displays:

- Shuttle identifier.
- Current operational status.
- Battery percentage.

Shuttle information is backed by database-stored values.

### 5.5 Auditor Dashboard

The dashboard provides:

- Current occupied storage count.
- Current free storage count.
- Seven-day occupancy history.
- Historical free-capacity information.
- Warehouse and pallet inspection information.

Historical sample data is used for reproducible reporting. Refer to [DESIGN.md](./DESIGN.md) for the interpretation of historical values.

### 5.6 User Administration

Administrators can manage application users, including creating accounts, assigning permitted roles, resetting passwords, and removing access.

### 5.7 Cross-Session Updates

The frontend polls relevant warehouse, shuttle, and dashboard information every four seconds to reflect changes made by other active sessions under normal network conditions.

## 6. Repository Structure

### Frontend Repository

```text
IIT-B-warehouse-management-ui/
│
├── src/
│   ├── components/
│   ├── pages/
│   ├── services/
│   └── ...
│
├── tests/
│
├── public/
│
├── .env.example
├── .gitignore
├── AI_USAGE.md
├── DESIGN.md
├── README.md
├── evaluation.json
├── index.html
├── package.json
├── package-lock.json
├── playwright.config.ts
├── render.yaml
├── tsconfig.app.json
├── tsconfig.json
├── tsconfig.node.json
└── vite.config.ts
```

The exact component organization is maintained in the source repository.

### Backend Repository

```text
IIT-B-warehouse-management-api/
│
├── config/
├── warehouse/
├── .env.example
├── .gitignore
├── Procfile
├── README.md
├── evaluation.json
├── manage.py
├── render.yaml
└── requirements.txt
```

The backend repository contains Django configuration, warehouse application logic, database migrations, and API implementation.

## 7. Local Development Setup

The UI and API run as separate applications.

### Prerequisites

- Node.js and npm.
- Python and pip.
- Git.
- SQLite for local evaluation.
- Chromium through Playwright.

Refer to the installed Vite version and backend README for the supported runtime versions.

### 7.1 Clone the Repositories

Clone the frontend:

```bash
git clone https://github.com/Magicalmutezzzzz/IIT-B-warehouse-management-ui.git

cd IIT-B-warehouse-management-ui
```

Clone the backend separately:

```bash
git clone https://github.com/Magicalmutezzzzz/IIT-B-warehouse-management-api.git
```

### 7.2 Backend Setup

Navigate to the API repository:

```bash
cd IIT-B-warehouse-management-api
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables using `.env.example` as a reference.

For local evaluation, provide:

- `SQLITE_PATH`
- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `CORS_ALLOWED_ORIGINS`
- `EVAL_ADMIN_USERNAME`
- `EVAL_ADMIN_PASSWORD`
- `EVAL_AUDITOR_USERNAME`
- `EVAL_AUDITOR_PASSWORD`
- `EVAL_TECHNICIAN_USERNAME`
- `EVAL_TECHNICIAN_PASSWORD`

Use your own disposable local credentials. Never commit actual passwords or secret keys.

Run database migrations:

```bash
python manage.py migrate --noinput
```

Prepare demo accounts and sample data:

```bash
python manage.py seed_demo
```

Start the backend:

```bash
python manage.py runserver 127.0.0.1:8000 --noreload
```

The backend health endpoint is:

```text
http://127.0.0.1:8000/health/
```

For additional backend setup information, refer to the [API README](https://github.com/Magicalmutezzzzz/IIT-B-warehouse-management-api/blob/main/README.md).

### 7.3 Frontend Setup

Navigate to the UI repository:

```bash
cd IIT-B-warehouse-management-ui
```

Install dependencies:

```bash
npm install
```

Configure the local API address and start the development server:

```bash
VITE_API_BASE_URL=http://127.0.0.1:8000 HOST=127.0.0.1 PORT=5173 npm start
```

Open:

```text
http://127.0.0.1:5173
```

Ensure that the backend is running before accessing the application.

## 8. Environment Configuration

### Frontend Environment Variables

| Variable | Purpose |
|---|---|
| `VITE_API_BASE_URL` | API address embedded in the frontend build |
| `API_BASE_URL` | API address fallback, if supported by frontend configuration |
| `REACT_APP_API_BASE_URL` | Additional API address fallback, if supported by frontend configuration |
| `HOST` | Development server host |
| `PORT` | Development server port |

The deployed frontend uses:

```env
VITE_API_BASE_URL=https://iit-b-warehouse-management-api.onrender.com
```

Vite embeds this value during the production build. A rebuild is required after changing it.

### Backend Environment Variables

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Hosted PostgreSQL connection |
| `SQLITE_PATH` | Local SQLite database path |
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | Debug configuration |
| `DJANGO_ALLOWED_HOSTS` | Permitted backend hosts |
| `CORS_ALLOWED_ORIGINS` | Permitted frontend origins |
| `EVAL_ADMIN_USERNAME` | Demo administrator username |
| `EVAL_ADMIN_PASSWORD` | Demo administrator password |
| `EVAL_AUDITOR_USERNAME` | Demo auditor username |
| `EVAL_AUDITOR_PASSWORD` | Demo auditor password |
| `EVAL_TECHNICIAN_USERNAME` | Demo technician username |
| `EVAL_TECHNICIAN_PASSWORD` | Demo technician password |

Use `.env.example` files for configuration reference. Do not commit real credentials.

## 9. Demo Accounts

The application provides three assessment demo roles.

| Role | Username |
|---|---|
| Admin | `demo_admin` |
| Auditor | `demo_auditor` |
| Technician | `demo_technician` |

Hosted passwords are unique, disposable values and are supplied separately through the IIT Bombay assessment submission form.

For local evaluation, the organizer supplies the six `EVAL_*` variables. Local tests must read these variables rather than hardcoding hosted credentials.

**Security note:** Passwords and secret keys are intentionally excluded from public repositories and documentation.

## 10. Testing

Playwright is used for candidate-authored end-to-end browser testing.

### Install Chromium

```bash
npx playwright install chromium
```

### Run the test suite

With the backend and frontend already running:

```bash
UI_BASE_URL=http://127.0.0.1:5173 \
EVAL_TECHNICIAN_USERNAME=demo_technician \
EVAL_TECHNICIAN_PASSWORD='your-disposable-local-password' \
npm test
```

The test suite:

- Uses Chromium.
- Runs against the existing UI and API.
- Does not start competing application servers through Playwright `webServer`.
- Uses a noninteractive execution command.
- Supports a full JSON reporter through `PLAYWRIGHT_JSON_OUTPUT_FILE`.

By default, the JSON report is written to:

```text
playwright-report/results.json
```

### Verified Test Results

As recorded in the development verification:

| Test suite | Recorded result |
|---|---|
| Playwright Chromium E2E | 1 test passed |
| Django warehouse API tests | 2 tests passed |

The Playwright workflow covers technician login, pallet loading, warehouse map updates, pallet inspection, and unloading.

The backend tests cover technician load/unload persistence and API-enforced technician/auditor permission boundaries.

These results describe the recorded local verification and should not be interpreted as proof that every possible workflow has been tested.

## 11. Deployment

The application is deployed using two separate Render services.

### Frontend

- Service type: Render Static Site.
- Build configuration: defined in `render.yaml`.
- Production API address: configured through `VITE_API_BASE_URL`.

### Backend

- Service type: Render Web Service.
- Framework: Django REST Framework.
- Hosted database: PostgreSQL.
- Startup and deployment configuration: defined in the API repository's `render.yaml`.

### CORS Configuration

The backend must permit the deployed frontend origin:

```env
CORS_ALLOWED_ORIGINS=https://iitb-warehouse-management-ui.onrender.com
```

The frontend and backend must use their actual deployed HTTPS URLs.

### Health Verification

Check the backend deployment using:

```text
https://iit-b-warehouse-management-api.onrender.com/health/
```

A successful health response confirms that the health endpoint is responding. It does not independently establish that every authenticated API workflow works.

### Hosting Limitations

The application uses free-tier hosting infrastructure. Services may experience cold starts after inactivity, depending on provider availability and free-tier policies.

Hosted persistence uses PostgreSQL rather than relying on an ephemeral application filesystem.

The assessment does not require paid hosting, physical shuttle hardware, or a custom domain.

## 12. Engineering Decisions and Limitations

The system is designed as a synthetic warehouse management exercise rather than a production industrial automation platform.

Key decisions include:

- One pallet per storage location.
- A1 acts as a transient transfer point.
- Loading and unloading operations complete immediately.
- Warehouse state is maintained in a persistent database.
- Role restrictions are enforced by the backend and reflected in the UI.
- Four-second polling is used for cross-session updates.
- Historical occupancy data is reproducible sample history.
- Shuttle status is database-backed; physical hardware communication and movement simulation are outside the assessment scope.

Further assumptions, data relationships, workflow constraints, validation decisions, failure handling, and deferred work are documented in [DESIGN.md](./DESIGN.md).

## 13. Documentation

The following documents are maintained in the frontend repository root:

| Document | Description |
|---|---|
| [README.md](./README.md) | Project overview, setup, deployment and testing |
| [DESIGN.md](./DESIGN.md) | Architecture, workflows, permissions and engineering decisions |
| [AI_USAGE.md](./AI_USAGE.md) | AI-assisted development, verification and corrections |

Backend-specific setup instructions are maintained in the API repository's README.

## 14. Assessment Submission

The final submission is made through the Google Form linked in the IIT Bombay assessment invitation email.

The submission includes:

1. Public frontend GitHub repository URL.
2. Public backend GitHub repository URL.
3. Full 40-character commit SHA for each repository.
4. Hosted frontend and backend HTTPS URLs.
5. Browser login URL.
6. Separate demo usernames and passwords for all three roles.
7. Playwright execution command.
8. Primary README path: `README.md`.
9. Deployment limitations and known incomplete features.
10. Required submission declaration.

Only the exact commits identified in the submission form are considered for evaluation.

---

**Project:** Atlas Warehouse Management System  
**Assessment:** IIT Bombay – Full-Stack Software Engineer Technical Assessment  
**Frontend:** React + TypeScript  
**Backend:** Django REST Framework  
**Database:** PostgreSQL / SQLite
