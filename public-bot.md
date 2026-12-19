# 🦖 PteroHub — Public Pterodactyl Discord Bot

> **Control your entire Pterodactyl panel from Discord.**  
> Create servers, manage nodes, perform power actions, and monitor live stats — without opening the web panel.

<p align="center">
  <b>Panel 1.x · Panel 2.0 · Auto-detect</b><br>
  <sub>Application API · Client API · Admin API (V2)</sub><br>
  <sub>Made by Zerioak</sub>
</p>

<p align="center">
  <a href="https://discord.com/oauth2/authorize?client_id=1580248800193159170&permissions=10256&integration_type=0&scope=bot">
    <img src="https://img.shields.io/badge/Invite%20PteroHub-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Invite PteroHub">
  </a>
  <a href="https://pterohub.illumicore.qzz.io">
    <img src="https://img.shields.io/badge/Website-111111?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Website">
  </a>
  <a href="https://discord.gg/QCPxrJ932s">
    <img src="https://img.shields.io/badge/Support%20Server-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Support Server">
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Bot-Public-brightgreen?style=flat-square" alt="Public Bot">
  <img src="https://img.shields.io/badge/Multi--Tenant-Launched-brightgreen?style=flat-square" alt="Multi-Tenant Launched">
  <img src="https://img.shields.io/badge/Panel-1.x%20%7C%202.0-blue?style=flat-square" alt="Panel Support">
  <img src="https://img.shields.io/badge/Version-1.0.3-blue?style=flat-square" alt="Version">
  <img src="https://img.shields.io/badge/Platform-Discord-5865F2?style=flat-square&logo=discord" alt="Discord">
</p>

---

## 🌐 Public Multi-Tenant Bot — Launched!

**PteroHub is now publicly available on Discord!**

The public multi-tenant version of PteroHub has officially launched. Multiple users can connect and manage their own Pterodactyl panels using the same Discord bot.

### What is multi-tenant?

Multi-tenancy allows multiple independent users to use PteroHub with their own panel configurations and API credentials.

- Connect your own Pterodactyl panel.
- Manage your panel directly from Discord.
- Use your own API credentials.
- Keep your panel configuration separate from other users.
- No need to host your own Discord bot.
- Access supported commands through a single public bot.

### 🚀 Get Started

1. [Invite PteroHub to your Discord server](https://discord.com/oauth2/authorize?client_id=1580248800193159170&permissions=10256&integration_type=0&scope=bot).
2. Run `/help` to explore available commands.
3. Follow the panel setup instructions.
4. Connect your own Pterodactyl panel.
5. Start managing your infrastructure directly from Discord.

**Website:** [pterohub.illumicore.qzz.io](https://pterohub.illumicore.qzz.io)

**Support:** [Join the PteroHub Discord Server](https://discord.gg/QCPxrJ932s)

---

## ✨ Features

- **Full panel control** from Discord slash commands
- **Auto V1 / V2** routing (nests ↔ tags, Application ↔ Admin API)
- **Live server stats** — CPU · RAM · Disk with progress bars
- **Power controls** — Start · Stop · Restart · Kill · Refresh
- **Server create wizard** with egg selection & variable auto-fill
- **Interactive `/help`** — browse every command by section
- **`/manage-your`** — users manage their own servers with a personal `ptlc_` key
- **Public multi-tenant access** — connect your own panel to the public bot
- **Automatic credential encryption** for stored API keys
- **Node management** — manage nodes and allocations
- **Modern Discord interface** — interactive command responses

> **There is no end.** We keep adding commands so you never need the Pterodactyl web panel — **only PteroHub.**

---

## 🚀 Version Roadmap

| Version | Status | Notes |
|--------:|:------:|-------|
| **V1 · 1.0.0** | ✅ Released | Solid base · core commands |
| **V2 · 1.0.2** | ✅ Released | Panel 2.0 · tags/eggs · Admin API routes |
| **V3 · 1.0.3** | 🟢 Released | Pro embeds · live stats · interactive help |
| **Public Bot** | 🟢 Online | Public Discord bot availability |
| **Multi-Tenant** | 🟢 Launched | Independent panel connections through one bot |

**Public multi-tenant launch is complete.** More commands, features, and improvements are coming.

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

- Admin commands are restricted to authorized users.
- `/manage-your` uses the user's own Client API key.
- Stored credentials are encrypted at rest.
- Multi-tenant panel configurations are kept separate.
- API keys and bot tokens must never be shared publicly.
- Only connect panels you own or are authorized to manage.

---

## 📦 Requirements — Self-Hosting

The following requirements apply only if you want to host your own instance of PteroHub.

**Public bot users do not need to self-host PteroHub.**

- Python **3.10+**
- A Discord bot token ([Discord Developer Portal](https://discord.com/developers/applications))
- Pterodactyl Panel **1.x** or **2.0**
- Application API key (`ptla_`)
- Client API key (`ptlc_`) from an **admin** account (for `/manage` + Panel 2.0 admin routes)

---

## ⚙️ Installation — Self-Hosting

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

## 🛠 Troubleshooting

| Issue | Fix |
|-------|-----|
| Commands missing | Wait for slash sync · check `applications.commands` scope |
| 401 / 403 | Check `ptla_` / `ptlc_` keys and permissions |
| 404 on mounts / roles / DB hosts | Confirm panel version · ensure admin `ptlc_` for V2 |
| No live stats on `/manage` | Set `PTERODACTYL_CLIENT_KEY` from an admin account |
| Panel connection failed | Check the panel URL and API credentials |
| Encryption key missing | Restore the original key alongside its database |

For additional assistance, join the [PteroHub Support Server](https://discord.gg/QCPxrJ932s).

---

## 📣 Public Bot Status

| Service | Status |
|---------|--------|
| Public Discord Bot | 🟢 Launched |
| Public Multi-Tenant | 🟢 Launched |
| Panel 1.x Support | ✅ Available |
| Panel 2.0 Support | ✅ Available |
| Website | 🌐 Available |
| Support Server | 💬 Available |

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

Refer to the repository's license for source code usage and distribution terms.

Public availability of the Discord bot does not automatically grant permission to redistribute its source code.

---

<p align="center">
  <b>Don’t open the panel. Open Discord.</b><br>
  <sub>PteroHub · Public Multi-Tenant Launched · Made by Zerioak</sub>
</p>
