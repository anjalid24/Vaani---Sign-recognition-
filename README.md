# VAANI

### A little practice. A closer connection.

An Indian Sign Language learning companion with a quiet green-and-ivory interface, a saved study collection and self-guided review. The repository also preserves the original Flask NGO/dictionary system and experimental desktop gesture classifier.

[Open the live learning companion](https://vaani-learning-demo.vercel.app/) · [Source](https://github.com/anjalid24/Vaani-Sign-recognition)

**The public preview is browser-only. It is not a sign translator, interpreter, recognition API or certified ISL course.**

![VAANI home on desktop](docs/screenshots/home-desktop.png)

## What works where

| Capability | Static learning companion | Local Flask application | Local ML experiment |
| --- | --- | --- | --- |
| Search/filter twelve study prompts | Yes | Same companion at `/` | Not applicable |
| Saved collection and self-review | On this browser only | On this browser only | Not applicable |
| Export / clear progress | JSON download and confirmed reset | Same | Not applicable |
| Video sign demonstrations | Link to official ISLRTC dictionary | Link plus operator-supplied local dictionary entries | No verified curriculum |
| Dictionary / events / NGO profiles | Not connected | Database-backed `/local` tools | Not applicable |
| NGO login, event posting, admin review | Not available | Server session + CSRF protected | Not applicable |
| Camera gesture classifier | No camera permissions | Cannot be launched by HTTP | Explicit desktop command only |

The prompt cards contain **words to study, not sign diagrams**. Follow the official [ISLRTC dictionary](https://divyangjan.depwd.gov.in/islrtc/) for video demonstrations and learn with Deaf educators. External links are resources, not partnerships or endorsements. The original repository contains gesture photos without a validated curriculum or established reuse provenance; they are not included in the public build.

## Learning companion

- Twelve word prompts grouped into Connection, People, Everyday and Learning.
- Literal search, category filters and honest empty states.
- Save a collection, then practise that set or a four-word starter set.
- Self-reviewed markers, not guessed accuracy scores or fluency claims.
- Download actual JSON progress; confirm before clearing the device.
- Only known prompt IDs are stored under `vaani-learning-v1` in localStorage. No account, analytics, uploads or API calls. If storage is blocked, changes last for the page only.
- Responsive layouts, semantic controls, skip link, focus-contained dialogs, Escape, status messages and reduced-motion support.

![Study prompts on desktop](docs/screenshots/library-desktop.png)

<details>
<summary>Phone view</summary>

<img src="docs/screenshots/home-mobile.png" alt="VAANI home on a narrow phone screen" width="320">

</details>

## Run the companion

No frontend packages to install. Requires Node.js 22+ to run tests/build, and Python 3 for a local static server.

```bash
git clone https://github.com/anjalid24/Vaani-Sign-recognition.git
cd Vaani-Sign-recognition
npm test
npm run build
python -m http.server 8080 --directory dist
```

Open `http://localhost:8080`. Hash routes work on static hosts without rewrite rules. The build is an explicit **six-file allowlist** from `public/`; it does not copy the old gesture photos, databases, training data, Python backend or credentials. Fonts load from Google Fonts, with local system fallbacks.

## Run the local Flask application

Python 3.11 is the tested baseline. Do not use a database from Git history.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
cp .env.example .env
python backend/run_server.py
```

Open `http://127.0.0.1:5000` for the companion, `/local` for dictionary/events/NGO tools and `/login.html` for local account tools. The first launch creates a fresh ignored `backend/instance/vaani.db`. It starts empty. There are no demo accounts, seeded partners or example events presented as real.

The local companion does not auto-query the API. Use `/local` explicitly to inspect and submit local data. Legacy dictionary/events/contact URLs lead to these tools. Local dictionary media paths are accepted only from same-origin `/assets/`.

### Configuration

Copy `.env.example`, then set private values locally, never in source:

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Independent random value, at least 32 characters for production. If absent in development, an ephemeral key invalidates sessions on restart. |
| `ADMIN_TOKEN` | Separate private random value, at least 32 characters. Admin login is disabled until configured. |
| `DATABASE_URL` | Optional PostgreSQL URL. Otherwise a new local SQLite file is used. |
| `COOKIE_SECURE` | Set `true` behind HTTPS in any hosted deployment. |
| `FLASK_ENV` | `production` enables startup enforcement for the session secret. |
| `RATELIMIT_STORAGE_URI` | Default process-local memory. Use shared Redis for multiple workers. |
| `SMTP_SERVER`, `SMTP_PORT`, `SENDER_EMAIL`, `SENDER_PASSWORD` | Optional STARTTLS mail transport for reviewed NGO requests. |

No client-side admin password or browser-stored password exists. Enter the configured admin token in the local account tools, approve a synthetic request, and the server creates a hashed NGO password. A private initial password is delivered through the configured SMTP transport, never in the API response or log. **Email delivery failure is reported, but account recovery and password reset/rotation are not implemented. Do not onboard real organizations until those workflows and operational controls are completed.**

### API outline

| Route | Access / behaviour |
| --- | --- |
| `GET /api/dictionary?search=...` | Public, bounded literal search, exact word sorted first |
| `GET /api/events`, `GET /api/ngos` | Public local data; NGO email/phone omitted |
| `POST /api/ngo/partner` | Validated request, five/hour per address |
| `POST /api/login` | Approved active NGO only, five/minute |
| `POST /api/admin/login` | Configured operator token, five/minute |
| `GET /api/admin/ngo-requests` | Admin session only |
| `POST /api/admin/ngo-request/action` | Admin session + CSRF |
| `POST /api/ngo/post-event` | Active NGO session + CSRF; identity derived server-side |
| `GET /api/session`, `POST /api/logout` | Session discovery and CSRF-protected logout |
| `POST /api/practice/start` | Always `410`; no web-triggered desktop process |

Writes in authenticated sessions require the `X-CSRF-Token` returned at login. Sessions use HttpOnly, SameSite cookies. Cross-origin credential access is not enabled.

## Desktop recognition experiment

The original `ai_service/` source, model, training data and label map are preserved. The map includes a small set such as hello, goodbye, namaste, help, yes and space. This is **not evidence of full ISL recognition, sentence translation or measured real-world accuracy**.

Use a separate local environment, a trusted camera and only model files you trust. Python pickle loading can execute code. Do not upload or load third-party pickle files. No model was deserialized and no camera/inference accuracy was tested during this refresh.

The legacy requirements pin scikit-learn 1.2.0, NumPy 1.24.3 and SciPy 1.10.1 to match the saved model. These are not the audited web requirements and need compatibility/security work before wider use. MediaPipe APIs have changed across versions; a reproducible tested model environment remains future work.

```bash
# In an isolated local ML environment, after reviewing its legacy dependencies:
python -m pip install -r ai_service/requirements.txt
python ai_service/inference_classifier.py
```

Training commands, if you deliberately want to regenerate local artifacts:

```bash
python ai_service/create_dataset.py
python ai_service/train_classifier.py
```

Do not run a pickle/model script on a production web host. Retraining, dataset consent/provenance, signer diversity, train/test leakage checks and validated evaluation are needed before making recognition claims.

## Checks

```bash
npm test                              # 8 pure state/filter tests
npm run build                         # allowlisted static bundle
python -m pytest -q                    # 20 Flask tests, synthetic in-memory DB
python -m pip_audit -r requirements.txt
```

The Flask suite covers authentication/authorization, CSRF, cross-NGO ID rejection, disabled accounts, input validation, literal dictionary search, logout, private profile fields, approval response privacy and a no-subprocess regression. Mail is mocked. It never reads the inherited databases or opens a camera/model.

Browser checks exercised five routes at 320, 390, 768 and 1440 pixels, search/filter/save/reload, dialog keyboard/Escape, review, JSON bytes, reset cancel/confirm and blocked storage. No horizontal overflow, page errors or demo API requests were observed. The web requirements audit had no known advisories at the refresh check; that is not a security certification and does not cover the legacy ML environment.

## Deployment and limits

The public version is static: `npm run build`, output `dist/`. `vercel.json` sets a restrictive camera/microphone/geolocation permissions policy and basic content-type/referrer headers. No backend, SMTP, database, paid service or camera model is provisioned with it.

For a separately reviewed server setup, `gunicorn wsgi:app` uses the application factory. Configure HTTPS, secure cookies, persistent database backups, shared rate limits, monitoring, account recovery, review concurrency and a proper operator identity system first. The current local admin token is a development/operator gate, not multi-admin RBAC or MFA. This refresh is not a complete production hardening audit.

Tracked SQLite files and the server log were removed from the current tree and ignored. They were not opened to inspect records. **Old Git history still contains them**; no history rewrite was performed. Existing operators must assess historical data exposure and rotate any real credentials independently. ML data/model files remain untouched.

## Layout

```text
public/            current dependency-free learning companion + inherited assets
scripts/build.mjs  strict public-build allowlist
backend/           Flask factory, local tools, SQLAlchemy models, optional mail
ai_service/        preserved experimental local classifier and training artifacts
tests/             synthetic Flask regression tests + JS state tests
docs/screenshots/  actual desktop/phone captures
```

### Resource acknowledgement

[Indian Sign Language Research and Training Centre dictionary](https://islrtc.nic.in/isl-dictionary/) and the [official dictionary portal](https://divyangjan.depwd.gov.in/islrtc/) are linked as learning resources. No dictionary videos are copied or rehosted. Original VAANI source and artwork are retained where used; no new license or ownership of inherited assets is asserted.
