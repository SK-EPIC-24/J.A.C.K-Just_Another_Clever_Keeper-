# JACK — Just Another Clever Keeper
Check it out :- j-a-c-k-just-another-clever-keeper.vercel.app
JACK is a local, research-aligned intelligent data-management system. It evaluates file size, access frequency, processing requirements, network conditions, sensitivity, and local resources before deciding where data should live and how it should be processed.

> Not everything belongs locally. Not everything belongs in the cloud. JACK decides.

## Current implementation

The prototype uses a transparent **rule-based decision engine**. It does not claim machine learning, trained models, or predictive accuracy. Machine-learning-based placement and caching are future scope.

Cloud storage is a **locally simulated cloud environment** under `storage/cloud_storage/`; it does not represent the performance of a commercial provider. Network latency is simulated for local experiments.

## Features

- Django + Django REST Framework backend with SQLite
- Safe physical storage in local, simulated cloud, cache, and processing directories
- Rule explanations and decision scores for each recommendation
- File upload, access logging, cache population, cache hit/miss records, and deletion
- CSV, JSON, TXT, image, and fallback file processing
- CPU, memory, disk, latency, transfer, and cache metrics from actual operations
- React/Vite command center with dashboard charts, Ask JACK, My Data, Research Mode, and Future Intelligence
- Django tests for the core decision rules

## Setup

### Prerequisites

- Python 3.11 or newer
- Node.js 18 or newer and npm
- Git

### Backend (Windows)

From the project root (`C:\Users\Shyamsunder\Desktop\JACK`), open PowerShell and run:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py test jack_app
python manage.py runserver
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` once in that terminal and activate again.

### Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The frontend expects the API at `http://127.0.0.1:8000/api` by default. Set `VITE_API_URL` when using another backend address.

### Quick run checklist

1. Start the backend using the commands above.
2. Start the frontend in a second terminal with `cd frontend; npm run dev`.
3. Keep both terminals open while using the application.
4. Run backend tests with `cd backend; python manage.py test jack_app`.
5. Create a production frontend bundle with `cd frontend; npm run build`.

## Upload this project to GitHub

The repository root is the folder containing this README:
`C:\Users\Shyamsunder\Desktop\JACK`.

### 1. Create an empty GitHub repository

1. Sign in to [GitHub](https://github.com).
2. Select **New repository**.
3. Enter a repository name, such as `jack`.
4. Choose **Private** or **Public**.
5. Do **not** add a README, `.gitignore`, or license because this project already contains them.
6. Select **Create repository** and copy the HTTPS URL.

### 2. Upload from PowerShell

Run these commands from the project root. Replace the URL with the one copied from GitHub:

```powershell
cd C:\Users\Shyamsunder\Desktop\JACK
git init
git add .
git status
git commit -m "Initial JACK project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

When GitHub asks for authentication, use a browser sign-in or a GitHub personal access token; do not put a password or token in the remote URL.

### 3. Verify the upload

1. Refresh the GitHub repository page.
2. Confirm that `README.md`, `backend`, `frontend`, `requirements.txt`, and `.env.example` are present.
3. Confirm that `.env`, `.venv`, `frontend/node_modules`, `backend/db.sqlite3`, and uploaded files are not present.

For future changes:

```powershell
cd C:\Users\Shyamsunder\Desktop\JACK
git add .
git commit -m "Describe the change"
git push
```

## API

- `GET /api/files/`
- `POST /api/files/upload/`
- `POST /api/files/{id}/access/`
- `POST /api/files/{id}/analyze/`
- `POST /api/files/{id}/process/`
- `POST /api/decisions/`
- `GET /api/metrics/`
- `GET /api/monitoring/`
- `GET|POST /api/experiments/`

## Research traceability

| Research concept | JACK implementation |
| --- | --- |
| Local storage | `storage/local_storage/` |
| Cloud storage | `storage/cloud_storage/` simulated locally |
| Intelligent access | File access endpoint and `AccessLog` |
| Caching | Cache directory, `CacheLog`, and cloud access population |
| Processing decision | `engine.py` and processing endpoint |
| Performance metrics | `metrics/`, `monitoring/`, and persisted logs |
| Experimental honesty | Measured values only; no fabricated improvements |
| Future ML | Future Intelligence page, clearly marked future scope |

## Limitations

This prototype uses a local simulated cloud, simulated network delay, fixed rules, and machine-dependent resource measurements. Advanced encryption, multi-user access-control optimization, real cloud deployment, and machine-learning prediction are not implemented.

## Team

- Shyamsunder Kadam — BV24AIDS-16
- Niyati Gaikwad — BV24AIDS-08
- Siddhi Kaloji — BV24AIDS-17
- Atharva Kesarkar — BV24AIDS-18

Batch: 1 | Group: NA2S
