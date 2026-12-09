# 🦅 Pterodactyl Discord Bot

Enterprise-grade **Pterodactyl Panel management from Discord**.

One codebase works with **Pterodactyl Panel 1.x** and **Panel 2.0**. The bot auto-detects your panel version and uses the correct API routes (nests on 1.x, tags + top-level eggs on 2.0).

Built with **discord.py 2.x** slash commands.

## Automatic Panel 1.x / 2.0 API switching

**One bot, both panels.** You do not need two installs.

On startup (and on first nest/egg call) the bot detects your panel:

| Detected | Nest / group API | Egg API |
|----------|------------------|---------|
| **Panel 1.x** | `GET /api/application/nests…` | `GET /api/application/nests/{id}/eggs…` |
| **Panel 2.0** | `GET /api/application/tags…` (shown as nests in Discord) | `GET /api/application/eggs…` |

All commands that touch nests, eggs, or server creation use this detection:

- `/nests *`, `/eggs *`
- `/servers create` wizard (egg list + variables + docker images)
- Any internal `list_nests` / `list_eggs` / `get_egg` call

Optional override in `.env` if auto-detect is wrong:

```env
PANEL_VERSION=1
# or
PANEL_VERSION=2
```

Leave `PANEL_VERSION` empty for automatic detection (recommended).

---

## Features

### Admin (owner-only)

| Area | Commands |
|------|----------|
| Nodes | `/nodes` overview, list, create, edit, delete, allocations, servers |
| Servers | `/servers` overview, list, create wizard, edit, suspend, unsuspend, reinstall, databases |
| Live control | `/manage` — start / stop / restart / kill + live CPU / RAM / Disk |
| Users | `/users` overview, list, create, edit, delete, roles, servers |
| Roles | `/roles` overview, list, create, edit, delete |
| Nests / Tags | `/nests` — nests on 1.x, tags mapped on 2.0 |
| Eggs | `/eggs` overview, list, servers-using-egg |
| Mounts | `/mounts` |
| Database hosts | `/database-hosts` |
| Help | `/help` interactive categories |

### User self-service

| Command | Who | What |
|---------|-----|------|
| `/manage-your` | Any Discord user | Connect **their own** Client API key, list only **their** servers, power controls, live stats, disconnect |

Server creation wizard auto-selects the correct egg, Docker images, startup command, and environment variables (including required fields like Build Number).

---

## Panel 1.x vs Panel 2.0

| Topic | Panel 1.x | Panel 2.0 |
|-------|-----------|-----------|
| Grouping | **Nests** | **Tags** (nests removed from Application API) |
| Eggs API | `/api/application/nests/{id}/eggs` | `/api/application/eggs` (+ optional `filter[tag]`) |
| Bot behaviour | Uses nest endpoints | Auto-detects via `/tags`, maps tags → nest-like shape for existing commands |
| Your bot config | Same `.env` | Same `.env` — no code fork required |

You do **not** need two bots or two branches. Install once; point `PTERODACTYL_URL` at either panel version.

---

## Requirements

- Python **3.10+**
- A Discord bot token ([Discord Developer Portal](https://discord.com/developers/applications))
- Pterodactyl Panel **1.x** or **2.0**
- Application API key (`ptla_…`) with permissions for the resources you manage
- Client API key (`ptlc_…`) from an **admin** account (for `/manage` live power/stats)
- Optional but required for `/manage-your`: Fernet encryption key for storing user credentials

---

## Installation

### 1. Clone / extract

```bash
# From the ZIP or your git repo
cd pterodactyl-discord-bot-main
```

### 2. Python environment (recommended)

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`requirements.txt`:

```
discord.py>=2.3.2
aiohttp>=3.9.0
python-dotenv>=1.0.0
cryptography>=42.0.0
```

### 3. Environment file

```bash
cp .env.example .env
nano .env   # or your preferred editor
```

### 4. Fill in `.env`

```env
# Discord
DISCORD_TOKEN=your_discord_bot_token_here
OWNER_ID=your_discord_user_id_here

# Panel (1.x or 2.0 — same variable)
PTERODACTYL_URL=https://panel.example.com

# Application API key (Admin → API → Application API Keys)
# Starts with ptla_
PTERODACTYL_API_KEY=ptla_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Client API key from an ADMIN panel account (Account → API Credentials)
# Used by /manage for live stats and power on any server
# Starts with ptlc_
PTERODACTYL_CLIENT_KEY=ptlc_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Required for /manage-your (encrypts user Client API keys at rest)
# Generate with the command below
CREDENTIAL_ENCRYPTION_KEY=
```

Generate the encryption key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Paste the output into `CREDENTIAL_ENCRYPTION_KEY`. **Do not lose this key** — if you change it, existing stored user keys cannot be decrypted and users must reconnect with `/manage-your`.

### 5. Discord bot permissions

Invite the bot with at least:

- `applications.commands`
- `bot` scope
- Send Messages, Embed Links, Use External Emojis (in channels where you use the bot)

Slash commands sync globally on startup (can take up to ~1 hour the first time; usually much faster).

### 6. Run

```bash
python main.py
```

You should see cogs load and `Synced N slash commands globally.`

Optional process manager:

```bash
# systemd, pm2, or screen/tmux
screen -S ptero-bot
python main.py
```

---

## Installing against Panel 1.x

1. Follow **Installation** above.
2. Set `PTERODACTYL_URL` to your 1.x panel.
3. Create an **Application API key** (`ptla_`) with access to users, servers, nodes, nests, eggs, etc.
4. Create a **Client API key** (`ptlc_`) while logged in as a panel admin (needed for `/manage`).
5. Start the bot. Nest/egg commands use classic `/api/application/nests…` routes.

No extra flags. Version is detected automatically.

---

## Installing against Panel 2.0

1. Follow **Installation** above (same steps).
2. Set `PTERODACTYL_URL` to your 2.0 panel.
3. Use the same types of keys (`ptla_` Application, `ptlc_` Client from an admin user).
4. Start the bot. On first API use it probes `GET /api/application/tags`:
   - If tags exist → Panel 2.0 mode (eggs via `/eggs`, nests commands show tags).
   - If 404 → treated as 1.x.

After upgrading a panel from 1.x → 2.0, **restart the bot** so it re-detects (detection is cached for the process lifetime).

---

## `/manage-your` (user self-service)

1. User runs `/manage-your`.
2. If not connected: modal asks for their **own** Client API key (`ptlc_…` from Account → API Credentials).
3. Bot validates the key against your panel, encrypts it, stores it by Discord user ID in `data/user_credentials.db`.
4. Next run shows **only servers that key can access**.
5. User can Start / Stop / Restart / Kill and view live stats (ephemeral).
6. **Disconnect** deletes their stored credentials.

### Security rules

- Never uses the Application API key or the global admin Client key for this command.
- One Discord user cannot read another user’s key or servers.
- Server IDs are always re-checked against a live list from that user’s key before power actions.
- Interaction ownership is checked on every button and select menu.

`CREDENTIAL_ENCRYPTION_KEY` must be set or the command will refuse to store keys.

---

## Commands overview

### Admin (owner only — `OWNER_ID`)

- `/help` — interactive help
- `/nodes *` — node & allocation management
- `/servers *` — full server lifecycle + create wizard
- `/manage` — pick any server, live stats, power controls
- `/users *` / `/roles *`
- `/nests *` / `/eggs *` (1.x nests or 2.0 tags)
- `/mounts *` / `/database-hosts *`

### Everyone

- `/manage-your` — personal servers only

---

## Project layout

```
pterodactyl-discord-bot-main/
├── main.py                 # Bot entry, cog loader, slash sync
├── config.py               # .env → settings
├── api_client.py           # Application API + Client API (1.x & 2.0)
├── credentials_db.py       # Encrypted user Client keys (SQLite + Fernet)
├── requirements.txt
├── .env.example
├── data/                   # Created at runtime (user_credentials.db)
└── cogs/
    ├── manage.py           # Admin /manage
    ├── manage_your.py      # User /manage-your
    ├── servers.py          # Server CRUD + create wizard
    ├── nodes.py
    ├── users.py
    ├── roles.py
    ├── nests.py            # Nests (1.x) / Tags (2.0)
    ├── eggs.py
    ├── mounts.py
    ├── database_hosts.py
    ├── help.py
    └── utils.py
```

---

## Troubleshooting

| Symptom | What to check |
|---------|----------------|
| `DISCORD_TOKEN is missing` | `.env` not loaded or empty token |
| Commands not showing | Wait for global sync; or re-invite with `applications.commands` |
| `401` / `403` from panel | Wrong key type or insufficient API permissions |
| Nest endpoints 404 | Panel is 2.0 — restart bot so it detects tags |
| Wrong egg on create | Fixed in v2: ensure you run the updated `cogs/servers.py` |
| `Build Number variable field is required` | Updated wizard sends all egg env defaults; restart bot after update |
| `/manage-your` encryption error | Set `CREDENTIAL_ENCRYPTION_KEY` (Fernet generate command above) |
| `/manage` can’t power servers | `PTERODACTYL_CLIENT_KEY` must be from an **admin** panel user |

---

## Security checklist

- Never commit `.env` or `data/user_credentials.db`
- Rotate Application / Client keys if leaked
- Keep `CREDENTIAL_ENCRYPTION_KEY` secret and backed up
- Restrict Discord bot to trusted guilds/channels
- Use owner-only admin commands (`OWNER_ID`)

---

## Version history

| Version | Notes |
|---------|--------|
| **2.0.0** | Panel 2.0 auto-detect (tags/eggs), `/manage-your`, Fernet credential store, create-wizard egg/variable fixes |
| 1.0.1 | `/manage` live stats + power buttons |
| 1.0.0 | Initial admin management suite |

---

## Support

- Support Discord: [https://discord.gg/z75Cj8YmaP](https://discord.gg/z75Cj8YmaP)
- Developer: [Zerioak](https://discord.com/users/Zerioak)

Made with ❤️ for the Pterodactyl community.
