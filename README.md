# COEUS

Mental-health care platform: private journal, mood and assessment check-ins, therapist booking, chat and video sessions, Paystack subscriptions.

| Folder | What it is |
|---|---|
| `coeus/` | Django app (clients, therapist portal, payments) |
| `frontend/` | Next.js marketing landing page |

## Run locally

```bash
# Django app → http://127.0.0.1:8000
cd coeus
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env        # then set DEBUG=True and fill in keys
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver

# Landing page → http://localhost:3000
cd frontend
npm ci && npm run dev
```

Tests: `cd coeus && .venv/bin/python manage.py test core`

## Useful commands

- `manage.py set_role <email> admin|therapist|user [--name "Dr. Name"]`
- `manage.py reencrypt_journals [--dry-run]` — move journal entries onto the current encryption key

All configuration is via environment variables; see `coeus/.env.example`.
