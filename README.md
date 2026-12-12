# Stuti Khatiwada — Astro + FastAPI Portfolio

A static Astro portfolio frontend paired with a separate Python FastAPI REST API. The frontend remains Astro; FastAPI only serves JSON and does not render web pages.

## Project structure

```text
backend/
  app/
    config.py             Environment-based API settings
    main.py               FastAPI app, CORS, size limit, and router setup
    data/projects.py      Python source for the five project records
    routes/               Health, project, and contact HTTP endpoints
    schemas/              Pydantic request and response models
    services/              Contact submission handling
  tests/                  FastAPI TestClient tests
  requirements.txt         Python dependencies
  .env.example             Backend configuration template
src/
  components/              Reusable hero, navigation, project, contact, and content sections
  data/                    Profile, projects, skills, education, and contact details
  layouts/                 Shared HTML, SEO metadata, and page shell
  lib/                      Shared API helper and response types
  pages/                    Homepage and dedicated Projects, Skills, Education, Contact routes
  scripts/                  Typed project-card hydration
  styles/                   Shared editorial visual design
public/images/              Project circuit diagram and portrait placeholder
.env.example                Frontend API URL template
```

### Page and content files

- Homepage: `src/pages/index.astro` (hero and message form only)
- Projects: `src/pages/projects.astro`, using `src/components/Projects.astro`
- Skills: `src/pages/skills.astro`, using `src/components/Skills.astro`
- Education: `src/pages/education.astro`, using `src/components/Education.astro`
- Contact: `src/pages/contact.astro`, using `src/components/Contact.astro`
- Header navigation: `src/components/Navbar.astro` and route links in `src/data/profile.js`
- Contact/social details: `src/data/contact.js`
- The homepage photo is served from `public/images/profile.jpg` and displayed by `src/components/Hero.astro`.

To update contact details, edit the `contactValues` object in `src/data/contact.js`. Use complete profile URLs for Instagram and LinkedIn; use an email address and phone numbers for the remaining fields. The file builds `mailto:`, `tel:`, and WhatsApp chat links from those values. Empty social profile values remain visible as placeholders and are not clickable. GitHub is already set to the supplied public profile.

The five project records are returned from `backend/app/data/projects.py`. Astro also keeps a matching static project list in `src/data/projects.js` so the page remains complete if the API is offline. When the API is available, the project cards are refreshed from its response. Keep those two project lists in sync when changing a project.

## How requests flow

1. Astro renders the existing portfolio, including project cards as a static fallback.
2. The browser's shared helper in `src/lib/api.js` requests `GET /api/projects`. The project section replaces its fallback cards only after a successful response.
3. The contact form submits JSON to `POST /api/contact`.
4. FastAPI validates the request and sends accepted contact submissions through Gmail SMTP.

The contact API emails the submission to `CONTACT_TO_EMAIL`. It does not store messages. A 202 response means Gmail accepted the message; SMTP delivery/configuration failures return an error instead.

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | Service status, backend name, and API version |
| `GET` | `/api/projects` | All five project records |
| `GET` | `/api/projects/{project_id}` | One project, or 404 |
| `POST` | `/api/contact` | Send a validated contact submission through Gmail SMTP |
| `GET` | `/docs` | Interactive OpenAPI docs |
| `GET` | `/redoc` | ReDoc API docs |
| `GET` | `/openapi.json` | OpenAPI schema |

Contact input limits: name 100 characters, email 254, subject 160, message 5000. The backend rejects contact request bodies larger than 16 KiB and includes a honeypot field for basic bot filtering. These are starter protections, not a complete anti-abuse or rate-limiting system.

## Run locally on Windows

Use Python 3.10+ and Node.js. Open the project in VS Code and use **two PowerShell terminals**.

### Terminal 1 — FastAPI

```powershell
cd .\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --env-file .env --host 127.0.0.1 --port 8000
```

The API is at `http://127.0.0.1:8000`. Open `http://127.0.0.1:8000/docs` to explore it.

If PowerShell blocks environment activation, either use `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal and activate again, or call the environment executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --env-file .env --host 127.0.0.1 --port 8000
```

### Terminal 2 — Astro

From the portfolio root:

```powershell
Copy-Item .env.example .env
npm install
npm run dev
```

Astro runs at `http://localhost:4321`. The root `.env.example` points the browser to the local API at `http://127.0.0.1:8000/api`.

### Tests and production build

With the backend virtual environment active and current directory `backend`:

```powershell
python -m pytest
```

From the project root, build the static Astro frontend:

```powershell
npm run check
npm run build
npm run preview
```

## Configuration and CORS

Backend settings are read from environment variables:

- `APP_NAME` — API title and health response name.
- `API_VERSION` — API version returned by the health endpoint.
- `ALLOWED_ORIGINS` — comma-separated exact browser origins (scheme + host + optional port).
- `MAX_REQUEST_BODY_BYTES` — contact body limit, 16384 by default.
- `SMTP_HOST` — Gmail SMTP host, `smtp.gmail.com` by default.
- `SMTP_PORT` — Gmail SMTP port, `587` by default (STARTTLS).
- `EMAIL_ADDRESS` — Gmail account used to authenticate and send the message.
- `EMAIL_APP_PASSWORD` — App Password for that Gmail account; keep it secret.
- `CONTACT_TO_EMAIL` — inbox that receives portfolio contact submissions.

For local development, the allowed origins default to `http://localhost:4321` and `http://127.0.0.1:4321`. In deployment, set `ALLOWED_ORIGINS` to the actual Astro site origin, for example `https://your-site.onrender.com`; do not use `*`.

The frontend's `PUBLIC_API_BASE_URL` is substituted into the client bundle at build time. It is public configuration, not a place for secrets. Set it in the Astro hosting environment before building:

```text
PUBLIC_API_BASE_URL=https://your-api.onrender.com/api
```

Set `PUBLIC_SITE_URL` to the real public Astro URL in the build environment as well. Astro uses it for the canonical/social URLs and sitemap integration; do not use an example or placeholder URL. For a local PowerShell production-build check:

```powershell
$env:PUBLIC_SITE_URL = Read-Host "Enter the deployed site URL"
npm run build
```

Enter the actual deployed URL when prompted. Without `PUBLIC_SITE_URL`, the local static build still succeeds, but Astro skips sitemap generation.

Do not commit `.env` files. The checked-in `.env.example` files contain local development values only.

## Free deployment option: Render

Render's official documentation currently lists free static sites and free web services. As checked on **December 9, 2026**, its free web services spin down after 15 minutes without traffic, may take about a minute to wake, have an ephemeral filesystem, and count toward monthly included usage (including 750 free instance hours per workspace/month). The free tier is intended for learning and prototypes, not production reliability. Terms and allowances can change; confirm the current [Render free plan details](https://render.com/docs/free) and [pricing](https://render.com/pricing) before deploying.

Deploy the backend and static frontend as **separate Render services** from the same GitHub repository:

### 1. Deploy FastAPI

1. Create a Render **Web Service** and connect this repository.
2. Set **Root Directory** to `backend`.
3. Set **Build Command** to `pip install -r requirements.txt`.
4. Set **Start Command** to `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
5. Select the **Free** instance for a learning deployment.
6. Add environment variables:
   - `APP_NAME=Stuti Khatiwada Portfolio API`
   - `API_VERSION=1.0.0`
   - `ALLOWED_ORIGINS=https://YOUR-FRONTEND.onrender.com` (replace with the real frontend origin)
   - `MAX_REQUEST_BODY_BYTES=16384`
7. Deploy, then test `https://YOUR-API.onrender.com/api/health` and `/docs`.

### 2. Deploy Astro

1. Create a Render **Static Site** and connect the same repository.
2. Set **Build Command** to `npm ci && npm run build`.
3. Set **Publish Directory** to `dist`.
4. Add `PUBLIC_API_BASE_URL=https://YOUR-API.onrender.com/api` as a build environment variable (replace with the deployed API URL).
6. Add `PUBLIC_SITE_URL=https://YOUR-FRONTEND.onrender.com` with the actual static-site URL assigned by Render.
7. Deploy or redeploy. Set the API's `ALLOWED_ORIGINS` to this exact static-site origin.

After changing the API URL or frontend origin, update the corresponding service environment variable and redeploy/rebuild. Configure the SMTP variables on the backend service, not in the frontend build environment.
