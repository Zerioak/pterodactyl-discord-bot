# 🦖 Pterodactyl Discord Bot — Private

> **Control your entire Pterodactyl panel from Discord.**  
> Create servers, manage nodes, power actions, live stats — without opening the web panel.

---

<p align="center">
  <b>Panel 1.x · Panel 2.0 · Auto-detect</b><br>
  <sub>Application API · Client API · Admin API (V2)</sub>
</p>

---

## ✨ Features

- **Full panel control** from Discord slash commands  
- **Auto V1 / V2** routing (nests ↔ tags, Application ↔ Admin API)  
- **Live server stats** — CPU · RAM · Disk with progress bars  
- **Power controls** — Start · Stop · Restart · Kill · Refresh  
- **Server create wizard** with correct egg selection & variable auto-fill  
- **Interactive `/help`** — browse every command by section  
- **`/manage-your`** — users manage their own servers with a personal `ptlc_` key  

> **There is no end.** We keep adding commands so you never need the Pterodactyl web panel — **only the bot**.

---

## 🚀 Version Roadmap

| Version | Status | Notes |
|--------:|:------:|-------|
| **V1 · 1.0.0** | ✅ Good | Solid base · core commands |
| **V2 · 1.0.2** | ✅ Support | Panel 2.0 · tags/eggs · Admin API routes |
| **V3 · 1.0.3** | 🟢 Released | Pro embeds · live stats · interactive help |

**Public multi-tenant bot — coming soon.**

---

## 📦 Requirements

- Python **3.10+**
- A Discord bot token ([Discord Developer Portal](https://discord.com/developers/applications))
- Pterodactyl Panel **1.x** or **2.0**
- Application API key (`ptla_`)
- Client API key (`ptlc_`) from an **admin** account (for `/manage` + Panel 2.0 admin routes)

---

## ⚙️ Installation

```bash
# 1. Extract the bot
unzip pterodactyl-discord-bot-v2.zip
cd pterodactyl-discord-bot-main

# 2. Virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Dependencies
pip install -r requirements.txt

# 4. Configure
cp .env.example .env
nano .env                        # or use any editor
```

## 🔑 Automatic Encryption Key Generation

The bot automatically generates a secure encryption key on the first startup. No manual setup is required.

- Automatically generates `CREDENTIAL_ENCRYPTION_KEY`.
- Saves the key in `data/credential_encryption.key`.
- Reuses the same key on every restart.
- Generates a unique key for each installation.
- Encrypts users' Pterodactyl API keys before storing them.
- Supports existing `CREDENTIAL_ENCRYPTION_KEY` environment variables.

**Important:**
- Never delete or share the encryption key.
- Keep the encryption key and database together.
- Use persistent storage for the `data/` folder.
- If the database exists but its encryption key is missing, the bot stops safely.
- Never upload the key to GitHub.

**Automatic generation. No manual configuration required.**

---

### `.env` example

```env
DISCORD_TOKEN=your_discord_bot_token
OWNER_ID=your_discord_user_id

PTERODACTYL_URL=https://panel.example.com
PTERODACTYL_API_KEY=ptla_xxxxxxxx
PTERODACTYL_CLIENT_KEY=ptlc_xxxxxxxx

# Optional — force panel version (otherwise auto-detect)
# PANEL_VERSION=1
# PANEL_VERSION=2
```

```bash
# 5. Run
python main.py
```

Invite the bot with **applications.commands** + **bot** scopes, then use slash commands in your server.

---

## 🎮 Supported Commands

### Help
| Command | Description |
|---------|-------------|
| `/help` | Interactive help — every section & command |

### Live control
| Command | Description |
|---------|-------------|
| `/manage` | Power + live **CPU / RAM / Disk %** (admin Client key) |
| `/manage-your` | Same stats for **your** servers (personal `ptlc_` key) |

### Nodes
| Command | Description |
|---------|-------------|
| `/nodes overview` | Summary |
| `/nodes list` | List nodes |
| `/nodes create` | Create node |
| `/nodes edit` | Edit node |
| `/nodes delete` | Delete node |
| `/nodes allocations` | List allocations |
| `/nodes create-allocations` | Create allocations |
| `/nodes delete-allocations` | Delete allocations |
| `/nodes servers` | Servers on a node |

### Servers
| Command | Description |
|---------|-------------|
| `/servers overview` | Summary |
| `/servers list` | List servers |
| `/servers create` | Create wizard (egg + variables) |
| `/servers edit-details` | Name / owner / description |
| `/servers edit-build` | Limits & allocation |
| `/servers edit-startup` | Startup / image / env |
| `/servers suspend` | Suspend |
| `/servers unsuspend` | Unsuspend |
| `/servers delete` | Delete permanently |
| `/servers databases` | Server databases |

### Users
| Command | Description |
|---------|-------------|
| `/users overview` | Summary |
| `/users list` | List users |
| `/users create` | Create user |
| `/users edit` | Edit user |
| `/users delete` | Delete user |
| `/users roles` | User roles |
| `/users servers` | Servers owned by user |

### Roles
| Command | Description |
|---------|-------------|
| `/roles overview` | Summary |
| `/roles list` | List roles |
| `/roles create` | Create role |
| `/roles edit` | Edit role |
| `/roles delete` | Delete role |

### Nests / Tags
| Command | Description |
|---------|-------------|
| `/nests overview` | Summary |
| `/nests list` | Nests (1.x) or Tags (2.0) |
| `/nests eggs` | Eggs in nest/tag |
| `/nests servers` | Servers using nest/tag |

### Eggs
| Command | Description |
|---------|-------------|
| `/eggs overview` | Summary |
| `/eggs list` | List eggs |
| `/eggs servers` | Servers using an egg |

### Mounts
| Command | Description |
|---------|-------------|
| `/mounts overview` | Summary |
| `/mounts list` | List mounts |
| `/mounts create` | Create mount |
| `/mounts edit` | Edit mount |
| `/mounts delete` | Delete mount |
| `/mounts nodes` | Related nodes |
| `/mounts eggs` | Related eggs |
| `/mounts servers` | Related servers |

### Database hosts
| Command | Description |
|---------|-------------|
| `/database-hosts overview` | Summary |
| `/database-hosts list` | List hosts |
| `/database-hosts create` | Create host |
| `/database-hosts edit` | Edit host |
| `/database-hosts delete` | Delete host |
| `/database-hosts databases` | Databases on host |

**55+ commands** — and growing.

---

## 🔄 Panel 1.x & 2.0

| Feature | Panel 1.x | Panel 2.0 |
|---------|-----------|-----------|
| Nests / eggs | `/api/application/nests` | Tags + top-level eggs |
| Mounts | `/api/application/mounts` | `/api/admin/mounts` |
| Database hosts | `/api/application/database-hosts` | `/api/admin/database-hosts` |
| Roles | `/api/application/roles` | `/api/admin/roles` |
| Servers · nodes · users | Application API | Application API |

Version is **auto-detected**. Override with `PANEL_VERSION=1` or `2` if needed.

> Panel 2.0 admin routes require a **root admin Client key** (`PTERODACTYL_CLIENT_KEY`).

---

## 🔐 Security

- Only the configured **`OWNER_ID`** can run admin commands  
- `/manage-your` uses the user’s own Client key (encrypted at rest when storage is enabled)  
- Never share `.env` or API keys  

---

## 🛠 Troubleshooting

| Issue | Fix |
|-------|-----|
| Commands missing | Wait for slash sync · re-invite with `applications.commands` |
| 401 / 403 | Check `ptla_` / `ptlc_` keys and permissions |
| 404 on mounts / roles / DB hosts | Confirm panel version · ensure admin `ptlc_` for V2 |
| No live stats on `/manage` | Set `PTERODACTYL_CLIENT_KEY` from an admin account |

---

## 📣 Public bot

**📚 PteroHub Documentation**

- [🌐 Public Bot Guide](./public-bot.md)
- [🛠️ Self-Hosting Guide](./README.md)

---

## 🌐 Official Links

| Resource | Link |
|----------|------|
| 🤖 Invite Bot | [Add PteroHub to Discord](https://discord.com/oauth2/authorize?client_id=1580248800193159170&permissions=10256&integration_type=0&scope=bot) |
| 🌍 Website | [pterohub.illumicore.qzz.io](https://pterohub.illumicore.qzz.io) |
| 💬 Support Server | [Join Discord](https://discord.gg/QCPxrJ932s) |
| 📂 GitHub | [PteroHub Repository](https://github.com/Zerioak/pterodactyl-discord-bot) |

---

## 📄 License

Private / personal use unless otherwise stated by the author.

---

<p align="center">
  <b>Don’t open the panel. Open Discord.</b><br>
  <sub>Pterodactyl Discord Bot · V3 1.0.3 Released · More commands incoming</sub>
</p>
