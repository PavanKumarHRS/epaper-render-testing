# Test → DEV → PROD pipeline

This backend never deploys straight to production.

```
  PR / push
      │
      ▼
  CI (test + lint)          ← .github/workflows/ci.yml
      │
      │  (only if tests pass)
      ▼
  Deploy DEV                ← push to `develop`/`dev` OR manual
      │                        .github/workflows/deploy-dev.yml
      │  (you verify on DEV)
      ▼
  Deploy PROD (manual only) ← workflow_dispatch + type "deploy-prod"
                               + GitHub Environment approval
                               .github/workflows/deploy-prod.yml
```

## 1. Local test (before any push)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
pytest tests/ -v
```

Optional full stack (API + MySQL):

```bash
docker compose up --build
curl http://127.0.0.1:8000/api/health
```

## 2. GitHub setup (one-time)

### Branch strategy

| Branch     | Role                                      |
|-----------|--------------------------------------------|
| `develop` / `dev` | Integration; auto-deploys to **DEV** after tests |
| `main`            | Stable; **no** auto-prod deploy              |
| PRs               | CI tests only                              |

### Secrets (repo → Settings → Secrets and variables → Actions)

**DEV**

| Secret           | Meaning                          |
|------------------|----------------------------------|
| `DEV_HOST`       | SSH hostname / IP                |
| `DEV_USER`       | SSH user                         |
| `DEV_SSH_KEY`    | Private key (full PEM)           |
| `DEV_PATH`       | Optional, default `/opt/epaper-backend` |
| `DEV_HEALTH_URL` | Optional, e.g. `https://dev-api.example.com/api/health` |

**PROD** (separate host / credentials)

| Secret            | Meaning        |
|-------------------|----------------|
| `PROD_HOST`       |                |
| `PROD_USER`       |                |
| `PROD_SSH_KEY`    |                |
| `PROD_PATH`       |                |
| `PROD_HEALTH_URL` |                |

On each server, create `/opt/epaper-backend/.env` from `.env.example` **once by hand**. Deploy never copies secrets from CI.

### Environments (required for safe prod)

1. GitHub → Settings → Environments  
2. Create **`development`** (optional URL, no reviewers needed).  
3. Create **`production`**:
   - Enable **Required reviewers** (pick at least one teammate).
   - Optional: wait timer.

Prod workflow will pause until a reviewer approves.

## 3. Day-to-day flow

1. Open PR → CI runs tests.  
2. Merge to `develop` → CI + **Deploy DEV** runs.  
3. Test the DEV URL (login, products, BLE smoke).  
4. When DEV is good: Actions → **Deploy — PROD (manual)** →  
   - confirm: `deploy-prod`  
   - image_tag: the DEV tag you tested (e.g. `dev-a1b2c3d`)  
   - wait for reviewer approval → prod deploy.

## 4. What is intentionally blocked

- No `on: push` for production.  
- `scripts/deploy.sh` refuses `APP_ENV=prod` unless `CONFIRM_PROD=yes`.  
- Prod job uses GitHub Environment `production` (manual approval).

## 5. After first clone checklist

- [ ] Remove committed `.env` from git history if it had real passwords; rotate MySQL/Oracle passwords.  
- [ ] Copy `.env.example` → server `.env` for dev and prod (different DB names).  
- [ ] Push workflows, set secrets, create Environments.  
- [ ] Run `pytest` locally, then open a test PR.
