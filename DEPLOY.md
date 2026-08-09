# Deploying Claude Forge (free tier)

Full stack: **backend on Render** (Docker, free) + **frontend on Vercel** (free) +
optional **Postgres on Neon** (free). Total setup ≈ 10 minutes.

## 0. Prerequisites

- An Anthropic API key from [console.anthropic.com](https://console.anthropic.com) —
  create a dedicated key (e.g. `claude-forge-demo`) and **set a monthly spend limit**
  on the account; the public demo is rate-limited but still spends real tokens.

## 1. Postgres on Neon (optional but recommended)

Without a database the demo still chats, but sessions, skills, scheduled agents,
memory, and audit are disabled.

1. Sign up at [neon.tech](https://neon.tech) (GitHub SSO works).
2. Create a project (e.g. `claude-forge`), any region close to your Render region.
3. From the connection details, note: host, database, user, password.

## 2. Backend on Render

1. Sign up at [render.com](https://render.com) with GitHub.
2. **New → Blueprint**, select this repo — Render reads `render.yaml` automatically.
   (Or **New → Web Service** → Docker runtime → free plan → health check `/health`.)
3. Set the environment variables it prompts for:

   | Var | Value |
   |-----|-------|
   | `ANTHROPIC_API_KEY` | your key |
   | `RDS_HOST` / `RDS_PORT` / `RDS_DATABASE` / `RDS_USERNAME` / `RDS_PASSWORD` | from Neon (skip all five for a DB-less demo, and also set `FORGE_FEATURES=integrations,feedback`) |

   `FORGE_DEMO_MODE=1`, `FORGE_MAX_CONCURRENT=2`, and `FORGE_CHAT_RATE_LIMIT=20`
   are already set by the blueprint.
4. Deploy. First build takes a few minutes. Verify:
   `curl https://<your-service>.onrender.com/health` → `{"status":"ok"}`.

> Free instances sleep after 15 minutes idle; the first request after that
> takes ~1 minute. Fine for a portfolio demo.

## 3. Frontend on Vercel

1. [vercel.com/new](https://vercel.com/new) → import this repo.
2. **Root Directory: `frontend`** (Framework: Next.js — autodetected).
3. Environment variables:

   | Var | Value |
   |-----|-------|
   | `BACKEND_URL` | `https://<your-service>.onrender.com` |
   | `UPLOAD_DIR` | `/tmp/uploads` |
   | `NEXT_PUBLIC_APP_NAME` | `Claude Forge` |
   | `NEXT_PUBLIC_BRAND_NAME` | `Forge` |

4. Deploy, open the URL, send a message, watch the SSE stream + tool traces.

## 4. After it works

- Add the live URL to the repo description and README badge.
- Link it from your portfolio.
- Keep an eye on usage at console.anthropic.com the first week.
