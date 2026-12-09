# Changelog — v2.0.0

## Panel 2.0 Compatibility

- Application API nest endpoints (`/api/application/nests…`) return 404 on Panel 2.0.
- `PterodactylClient` now auto-detects version via `/tags`.
- On 2.0: `list_nests()` maps tags into a nest-compatible shape; `list_eggs` / `get_egg` / `list_all_eggs` use top-level `/eggs` and optional `filter[tag]`.
- Existing `/nests` and `/eggs` admin commands continue to work on both 1.x and 2.0.

## New: `/manage-your` (user self-service)

- Users submit their own Client API key (`ptlc_…`) via a Discord Modal.
- Key is validated against `GET /api/client/account`, then stored encrypted (Fernet) in SQLite keyed by Discord user ID.
- Dashboard lists only servers returned by that user's Client API.
- Power actions (start/stop/restart/kill) and live stats use the same key.
- Every interaction re-checks `interaction.user.id` and re-fetches the accessible server list before acting.
- Disconnect button permanently deletes the stored credentials.
- Never uses Application API key or the global `PTERODACTYL_CLIENT_KEY` for this flow.

## Security requirements satisfied

1. No cross-user key access.
2. No trust of user-supplied server identifiers without live ownership verification.
3. Ephemeral-only responses for personal data.
4. Encryption key must be set via `CREDENTIAL_ENCRYPTION_KEY` (never hardcoded).
5. Admin `/manage` remains separate and owner-restricted.

## New files

- `credentials_db.py` — SQLite + Fernet storage
- `cogs/manage_your.py` — `/manage-your` command + UI

## Config changes

- `.env.example` adds `CREDENTIAL_ENCRYPTION_KEY`
- `requirements.txt` adds `cryptography>=42.0.0`
- `BOT_VERSION` → `2.0.0`

## Setup notes

```bash
pip install -r requirements.txt
cp .env.example .env
# Generate encryption key:
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Paste into CREDENTIAL_ENCRYPTION_KEY in .env
python main.py
```

Database file is created at `data/user_credentials.db` on first run.

## Limitations / not live-tested against a panel

- API route shapes follow official Panel 2.0 documentation; no live panel was available in this environment.
- Panel 1.x nests path remains supported via the version detector.
- If `CREDENTIAL_ENCRYPTION_KEY` is rotated, existing stored user keys become undecryptable (users must reconnect).
