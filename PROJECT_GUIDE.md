# Gunners Matchday Hub - DevOps Project Guide

## 1. Project Overview

Gunners Matchday Hub is a three-tier fan application for submitting Arsenal match predictions and viewing a leaderboard.

- **Frontend:** HTML, CSS, and vanilla JavaScript
- **Backend:** Node.js and Express REST API
- **Database:** PostgreSQL
- **Main feature:** Fans submit score predictions, match results are finalized, and points are calculated

The project must be completed for the Final-Term Lab Exam under the following sections:

| Section | Exam marks | Required deliverable |
|---|---:|---|
| A - Containerization | 10 | Frontend, backend, database Dockerfiles; Docker Compose; running containers |
| B - CI/CD | 10 | Jenkins or GitHub Actions pipeline with build, tests, image push, and deployment |
| C - Kubernetes | 10 | Kubernetes cluster, manifests, pods/services, reachable application |
| D - Selenium | 5 | At least three automated tests and execution evidence |
| E - Report and submission | 15 | Source code, screenshots, report, ZIP named with registration number |

---

## 2. Current Project Structure

```text
gunnersHub-full/
|-- docker-compose.yml         # Three-service local stack and image definitions
|-- selenium_test.py           # Selenium browser test
|-- backend/
|   |-- Dockerfile             # Node.js API image
|   |-- server.js              # Express API and PostgreSQL queries
|   `-- package.json           # Backend dependencies and start command
|-- database/
|   |-- Dockerfile             # PostgreSQL image with initialization script
|   `-- init.sql               # PostgreSQL schema and seed data
`-- frontend/
    |-- Dockerfile             # Nginx static frontend image
    |-- nginx.conf             # Static hosting and API reverse proxy
    |-- index.html             # Page structure and tabs
    |-- style.css              # Visual design
    `-- app.js                 # API calls and dynamic rendering
```

The three Dockerfiles and Compose configuration are present. CI/CD and Kubernetes files have not yet been added.

---

## 3. Application Architecture

```text
Browser
  |
  | HTTP
  v
Frontend (HTML/CSS/JavaScript)
  |
  | Fetch requests to /api/*
  v
Backend (Express REST API)
  |
  | PostgreSQL protocol
  v
PostgreSQL Database
```

### Request flow

1. `frontend/app.js` loads `/api/fixtures` when the page starts.
2. The Express backend executes SQL through `pg`.
3. PostgreSQL returns fixtures or leaderboard data.
4. JavaScript updates the HTML dynamically.

In Docker Compose, Nginx serves the frontend. It forwards `/api/` and `/health` requests to the separate Express backend service, which connects to PostgreSQL on the Compose network.

---

## 4. Frontend Guide

### `frontend/index.html`

This is the main page. It contains:

- Hero header
- `Fixtures & Predictions` tab
- `Leaderboard` tab
- Fixture container
- Leaderboard table
- Footer

The HTML also loads `style.css` and `app.js`.

### `frontend/app.js`

Main responsibilities:

- `showTab(name)` switches between fixtures and leaderboard
- `loadFixtures()` gets `/api/fixtures`
- `submitPrediction()` submits a score to `/api/predictions`
- `simulateResult()` finalizes a fixture through `/api/fixtures/:id/finalize`
- `resetDemo()` clears predictions and recent results
- `loadLeaderboard()` gets and renders `/api/leaderboard`

The frontend uses relative API paths such as `/api/fixtures`. This works when served by the Express backend or when a reverse proxy forwards `/api` to the backend.

### `frontend/style.css`

The page uses a football-club-inspired Arsenal style.

#### Colors

| Use | Hex |
|---|---|
| Arsenal red | `#EF0107` |
| Dark red hero end | `#9C0004` |
| Arsenal blue | `#023474` |
| Spurs navy example | `#132257` |
| Page background | `#F0F2F5` |
| Main text | `#333333` |
| Border/background neutral | `#EEEEEE` / `#F4F4F4` |
| Success text | `#006600` |
| Error text | `#AA0000` |

#### Font

The project uses the system font stack:

```css
font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
```

Responsive behavior is provided by the media query that changes the grid layout to one column below `768px`.

---

## 5. Backend Guide

### `backend/server.js`

The backend:

- Starts an Express server
- Parses JSON request bodies
- Enables CORS
- Connects to PostgreSQL using environment variables
- Exposes health, fixtures, predictions, admin, and leaderboard endpoints

Nginx serves the static frontend and proxies API and health requests to the backend.

### Database environment variables

| Variable | Meaning | Docker Compose value |
|---|---|---|
| `DB_USER` | PostgreSQL username | `arsenal_user` |
| `DB_HOST` | Database hostname | `db` |
| `DB_NAME` | Database name | `gunners_db` |
| `DB_PASSWORD` | PostgreSQL password | `arsenal_password` |
| `DB_PORT` | PostgreSQL port | `5432` |
| `PORT` | Backend listening port | `3000` |

### API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check backend and database health |
| GET | `/api/whoami` | Return container hostname and address |
| GET | `/api/fixtures` | Return fixtures and prediction counts |
| GET | `/api/fixtures/:id/predictions` | Return predictions for one fixture |
| POST | `/api/predictions` | Submit a prediction |
| POST | `/api/fixtures/:id/finalize` | Set a match score and finalize it |
| POST | `/api/admin/reset` | Reset demo predictions and results |
| GET | `/api/leaderboard` | Calculate points and rank fans |

### `backend/package.json`

The backend dependencies are:

- `express`
- `pg`
- `cors`

The start command is:

```text
npm start
```

---

## 6. Database Guide

### `init.sql`

The database uses PostgreSQL and initializes two tables.

#### `fixtures`

| Column | Type | Purpose |
|---|---|---|
| `id` | SERIAL | Fixture primary key |
| `opponent` | VARCHAR | Opposing team |
| `competition` | VARCHAR | Competition name |
| `match_date` | TIMESTAMP | Match date and time |
| `venue` | VARCHAR | Home or away |
| `home_score` | INTEGER, nullable | Arsenal score |
| `away_score` | INTEGER, nullable | Opponent score |
| `created_at` | TIMESTAMP | Row creation time |

#### `predictions`

| Column | Type | Purpose |
|---|---|---|
| `id` | SERIAL | Prediction primary key |
| `fixture_id` | INTEGER | Foreign key to `fixtures.id` |
| `username` | VARCHAR | Fan name |
| `home_score` | INTEGER | Predicted Arsenal score |
| `away_score` | INTEGER | Predicted opponent score |
| `created_at` | TIMESTAMP | Submission time |

The table relationship is `fixtures (1) -> predictions (many)`.

### Scoring

- Exact score: **3 points**
- Correct winner or draw: **1 point**
- Wrong winner or result: **0 points**

---

## 7. How to Run Locally

Open a terminal in the project root (`gunnersHub-full`).

### Option A: Docker Compose

```powershell
docker compose up --build
```

Open:

```text
http://localhost
```

Useful commands:

```powershell
docker compose ps
docker compose logs -f
docker compose down
docker compose down -v
```

`docker compose down -v` removes the PostgreSQL volume and resets database data.
`docker compose down --remove-orphans` stops the project services and removes orphaned Compose containers without deleting the database volume.

Check application and database connectivity:

```powershell
docker compose ps
Invoke-RestMethod http://localhost/health
Invoke-RestMethod http://localhost/api/fixtures
```

The frontend is available at `http://localhost`; `/health` should return `status: healthy` and `db: connected`.

### Option B: Node.js directly

Start PostgreSQL separately, then set environment variables in PowerShell:

```powershell
$env:DB_USER="arsenal_user"
$env:DB_HOST="localhost"
$env:DB_NAME="gunners_db"
$env:DB_PASSWORD="arsenal_password"
$env:DB_PORT="5432"
cd backend
npm install
npm start
```

Open:

```text
http://localhost:3000
```

---

## 8. Section A: Containerization

### Current implementation

The project has a separate image for each service:

```text
frontend/Dockerfile
backend/Dockerfile
database/Dockerfile
```

The frontend uses Nginx, the backend uses Node.js and Express, and the database uses PostgreSQL with `database/init.sql` for initialization. Nginx proxies API and health requests to the `backend` Compose service.

`docker-compose.yml` starts:

- `frontend`
- `backend`
- `db`

It configures:

- A shared `gunners_network`
- Backend/database environment variables and service dependencies
- The `arsenal_pg_data` named database volume
- Host ports `80` (frontend) and `3000` (backend)
- Separate build contexts and Docker Hub image names for all three services

Service flow:

```text
Browser -> frontend:80 -> backend:3000 -> db:5432
```

### Verification completed

```powershell
docker compose up --build -d
docker compose ps
Invoke-WebRequest http://localhost/ -UseBasicParsing
Invoke-RestMethod http://localhost/health
Invoke-RestMethod http://localhost/api/fixtures
docker compose push
```

The local stack was checked on 2026-12-21: all three containers were running, backend and database reported healthy, the homepage returned HTTP 200, `/health` reported the database connected, and `/api/fixtures` returned fixture data. The user also reported successful pushes for the backend, frontend, and database images. The frontend has no Compose healthcheck, so its status appears as `Up`, not `(healthy)`.

These checks verify the local Compose stack and a manual image push. They do not verify a CI/CD pipeline or Kubernetes deployment.

---

## 9. Section B: CI/CD Tasks

Choose GitHub Actions or Jenkins.

### Recommended GitHub Actions structure

Create `.github/workflows/ci-cd.yml` or `.gitlab-ci.yml`.

The pipeline must contain:

1. Build frontend
2. Install backend dependencies
3. Run automated tests
4. Build Docker images
5. Push images to Docker Hub or another registry
6. Deploy to Kubernetes or a staging server

### Trigger

Run the workflow for:

- Push to `main`
- Pull requests

### Required secrets

Examples:

- Docker Hub username
- Docker Hub token/password
- Kubernetes config or staging server credentials

Never put passwords or tokens directly in the workflow file.

### GitHub Actions basic flow

```yaml
on:
  push:
    branches: [main]
  pull_request:

jobs:
  build-test-push-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      # Checkout
      # Build frontend and backend
      # Run tests
      # Login to Docker Hub
      # Build and push images
      # Deploy to Kubernetes
```

The JavaScript project currently has no automated test script. Add a test framework or a backend health/test command before completing CI/CD.

Required evidence:

- Pipeline file
- Successful pipeline run
- All stages shown as completed

---

## 10. Section C: Kubernetes Tasks

Create a `kubernetes/` folder with manifests for the frontend, backend, and database.

Recommended files:

```text
kubernetes/
|-- 00-namespace.yaml
|-- 10-postgres-secret.yaml
|-- 11-postgres-persistent-volume.yaml
|-- 12-postgres-persistent-volume-claim.yaml
|-- 20-postgres-deployment.yaml
|-- 21-postgres-service.yaml
|-- 30-backend-deployment.yaml
|-- 31-backend-service.yaml
|-- 40-frontend-deployment.yaml
|-- 41-frontend-service.yaml
`-- 50-ingress.yaml
```

At minimum, each application tier needs:

- A `Deployment`
- A `Service`
- Database persistent storage
- Secrets for database credentials
- Replicas for the application tiers
- Container image names from Docker Hub

### Database configuration

The backend Pod must receive the same database values used in Compose:

```text
DB_HOST=postgres-service
DB_NAME=gunners_db
DB_USER=arsenal_user
DB_PASSWORD=<secret>
DB_PORT=5432
```

### Reachable application

One practical local option is Docker Desktop Kubernetes. Use a `LoadBalancer` or `NodePort` frontend Service, or install an ingress controller. Record the final local URL.

Apply and inspect:

```powershell
kubectl apply -f kubernetes/
kubectl get pods
kubectl get deployments
kubectl get svc
kubectl get pvc
kubectl logs deployment/backend
```

Verify:

- Pods show `Running`
- Frontend Service is reachable
- Frontend calls the backend
- Backend `/health` reports the database as connected
- PostgreSQL data remains after restarting a Pod

Required evidence:

- `kubectl get pods`
- `kubectl get svc`
- Screenshot of running app
- Screenshot showing frontend/backend/database connectivity

---

## 11. Section D: Selenium Tasks

The existing `selenium_test.py` contains an end-to-end browser flow. Improve it into at least three clearly named tests, for example:

1. **Homepage loads**
   - Open the app
   - Verify the page title
   - Verify the fixtures tab is visible

2. **Prediction submission works**
   - Find an upcoming fixture
   - Enter a username and scores
   - Submit the form
   - Verify the fixture prediction count changes

3. **Leaderboard updates**
   - Finalize a fixture
   - Open the leaderboard tab
   - Verify a submitted username appears in the table

### Improve the test script

Before submission:

- Replace the hard-coded AWS URL with an environment variable or command-line argument
- Add headless browser support
- Add explicit wait conditions
- Exit with a failure code when an assertion fails
- Use Selenium or `pytest` test names
- Add `selenium` and test dependencies to a `requirements.txt`

Example URL configuration:

```python
import os

APP_URL = os.getenv("APP_URL", "http://localhost")
```

Run on Windows:

```powershell
python -m pip install selenium
$env:APP_URL="http://localhost"
python selenium_test.py
```

Required evidence:

- Selenium source code
- Screenshot of test execution
- Screenshots showing pass/fail results

---

## 12. Current Status and Missing Work

### Completed and verified

- Frontend page and responsive design
- Frontend fixture and leaderboard interactions
- Express REST API and `/health` endpoint
- PostgreSQL schema and seed data
- Separate frontend, backend, and database Dockerfiles
- Three-service Docker Compose configuration with a named database volume
- Local Compose startup with all three containers running
- Frontend homepage returning HTTP 200
- Backend/database health checks and `/health` database connectivity
- `/api/fixtures` responding with fixture data
- Manual Docker Hub push of the three service images (reported successful)
- Selenium end-to-end script

### Still needed

- CI/CD pipeline
- Kubernetes manifests
- Kubernetes deployment and service verification
- Persistent volume configuration in Kubernetes
- Selenium test split into at least three named tests
- Automated tests and a test command suitable for CI
- Submission report and screenshots
- ZIP archive named with the registration number

Containerization and the reported manual registry push are done; the next implementation milestone is CI/CD. The current Selenium file is one end-to-end flow, not three independently named tests, and `backend/package.json` does not define a test script. Add and verify automated tests as part of CI/CD preparation.

### Command/output note

The reported `Expand-Archive` command failed because `C:\Users\USER\Downloads\gunnersHub-full.zip` did not exist at that path (or was not a valid file). That command therefore did not extract or update the project. PowerShell continued with later commands, so Compose used the files already present in the project folder. The root-level `Dockerfile` and `init.sql` do not exist in the current layout; their service-specific counterparts are under `backend/`, `database/`, and `frontend/`.

---

## 13. Recommended Implementation Order

1. Add automated tests and a test command for CI.
2. Create a Jenkins or GitHub Actions pipeline.
3. Configure the pipeline to build, test, push images, and deploy to a selected target.
4. Create Kubernetes manifests.
5. Deploy with Docker Desktop Kubernetes or a local cluster.
6. Verify pods, services, app, backend, and database.
7. Capture screenshots for every section.
8. Write the PDF or Word report.
9. ZIP every deliverable using the registration number as the filename.

---

## 14. Screenshot Checklist

Capture clear images that include the terminal command or browser address.

### Containerization

- `docker compose ps`
- All three containers running
- PostgreSQL volume
- Application in browser

### CI/CD

- Pipeline file open in editor
- Pipeline trigger setting
- Full successful pipeline run
- Docker image pushed to registry
- Deployment step completed

### Kubernetes

- `kubectl get pods`
- `kubectl get svc`
- `kubectl get pvc`
- Backend `/health`
- Frontend in browser
- Any pod restart or persistence evidence

### Selenium

- Test code
- Test execution terminal
- Browser result
- Fixtures and leaderboard state

---

## 15. Viva Preparation

Be ready to explain:

- How Docker containers communicate
- What a Dockerfile does
- How Docker Compose networking works
- How a named volume persists PostgreSQL data
- Why the frontend, backend, and database are separate tiers
- How the CI/CD pipeline is triggered
- Where Docker images are pushed
- How Kubernetes Deployments and Services differ
- How a backend Pod discovers PostgreSQL
- How Kubernetes persistent storage works
- What the Selenium script verifies
- How the leaderboard is calculated
- How to show that the database is connected

---

## 16. Final Submission Checklist

- [ ] Final source code
- [x] Separate frontend Dockerfile
- [x] Separate backend Dockerfile
- [x] Database Dockerfile
- [x] Three-service `docker-compose.yml`
- [x] Local container startup and backend/database health verification
- [x] Docker Hub push of frontend, backend, and database images (manual)
- [ ] CI/CD pipeline file
- [ ] Kubernetes YAML files
- [ ] At least three Selenium tests
- [ ] Docker container screenshot
- [ ] Registry push screenshot/evidence
- [ ] Pipeline run screenshot
- [ ] `kubectl get pods` screenshot
- [ ] `kubectl get svc` screenshot
- [ ] Running application screenshot
- [ ] Selenium execution screenshot
- [ ] PDF or Word report
- [ ] Zip file named with registration number
