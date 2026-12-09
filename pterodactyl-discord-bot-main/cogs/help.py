"""Interactive /help — section selector for every command group."""
from __future__ import annotations

import datetime
from typing import Dict, List, Tuple

import discord
from discord import app_commands
from discord.ext import commands

from config import Colors, FOOTER_TEXT
try:
    from config import BOT_NAME, BOT_VERSION
except ImportError:
    BOT_NAME, BOT_VERSION = "Pterodactyl Bot", "2.x"


# (emoji, title, color, lines)
SECTIONS: Dict[str, Tuple[str, str, discord.Color, List[str]]] = {
    "nodes": (
        "🖥",
        "Nodes",
        Colors.NODES,
        [
            "`/nodes overview` — Summary",
            "`/nodes list` — All nodes",
            "`/nodes create` — Create node",
            "`/nodes edit` — Edit node",
            "`/nodes delete` — Delete node",
            "`/nodes allocations` — List allocations",
            "`/nodes create-allocations` — Add allocations",
            "`/nodes delete-allocations` — Remove allocations",
            "`/nodes servers` — Servers on a node",
        ],
    ),
    "servers": (
        "🌐",
        "Servers",
        Colors.SERVERS,
        [
            "`/servers overview` — Summary",
            "`/servers list` — All servers",
            "`/servers create` — Create wizard",
            "`/servers edit-details` — Name / owner / description",
            "`/servers edit-build` — Limits & allocation",
            "`/servers edit-startup` — Startup / image / env",
            "`/servers suspend` · `/servers unsuspend`",
            "`/servers delete` — Permanent delete",
            "`/servers databases` — Server databases",
        ],
    ),
    "users": (
        "👤",
        "Users",
        Colors.USERS,
        [
            "`/users overview` — Summary",
            "`/users list` — All users",
            "`/users create` — Create user",
            "`/users edit` — Edit user",
            "`/users delete` — Delete user",
            "`/users roles` — User roles",
            "`/users servers` — Servers owned by user",
        ],
    ),
    "roles": (
        "🛡",
        "Roles",
        Colors.ROLES,
        [
            "`/roles overview` — Summary",
            "`/roles list` — All roles",
            "`/roles create` — Create role",
            "`/roles edit` — Edit role",
            "`/roles delete` — Delete role",
            "_V1: Application API · V2: `/api/admin/roles`_",
        ],
    ),
    "nests": (
        "🪺",
        "Nests / Tags",
        Colors.NESTS,
        [
            "`/nests overview` — Summary",
            "`/nests list` — Nests (1.x) / Tags (2.0)",
            "`/nests eggs` — Eggs in a nest/tag",
            "`/nests servers` — Servers using a nest/tag",
        ],
    ),
    "eggs": (
        "🥚",
        "Eggs",
        Colors.EGGS,
        [
            "`/eggs overview` — Summary",
            "`/eggs list` — All eggs",
            "`/eggs servers` — Servers using an egg",
        ],
    ),
    "mounts": (
        "📁",
        "Mounts",
        Colors.MOUNTS,
        [
            "`/mounts overview` — Summary",
            "`/mounts list` — All mounts",
            "`/mounts create` — Create mount",
            "`/mounts edit` — Edit mount",
            "`/mounts delete` — Delete mount",
            "`/mounts nodes` · `/mounts eggs` · `/mounts servers`",
            "_V1: Application · V2: `/api/admin/mounts`_",
        ],
    ),
    "dbhosts": (
        "🗄",
        "Database Hosts",
        Colors.DB_HOSTS,
        [
            "`/database-hosts overview` — Summary",
            "`/database-hosts list` — All hosts",
            "`/database-hosts create` — Create host",
            "`/database-hosts edit` — Edit host",
            "`/database-hosts delete` — Delete host",
            "`/database-hosts databases` — Databases on host",
            "_V1: Application · V2: `/api/admin/database-hosts`_",
        ],
    ),
    "manage": (
        "⚡",
        "Live Control",
        Colors.SERVERS,
        [
            "`/manage` — Power controls + live stats (Application view)",
            "`/manage-your` — Power controls for servers on your Client key",
            "Buttons: **Start** · **Stop** · **Restart** · **Kill**",
        ],
    ),
}


def _home_embed() -> discord.Embed:
    e = discord.Embed(
        title=f"📖 {BOT_NAME} · Help",
        description=(
            f"**v{BOT_VERSION}** · Private panel bot · **1.x & 2.0**\n\n"
            "Use the menu below to open a **command section**."
        ),
        color=Colors.INFO,
        timestamp=datetime.datetime.now(datetime.timezone.utc),
    )
    e.add_field(
        name="Quick start",
        value=(
            "1. `/panel add`\n"
            "2. `/panel status`\n"
            "3. `/servers list` · `/manage`"
        ),
        inline=True,
    )
    e.add_field(
        name="Sections",
        value=(
            "🔗 Panel · 🖥 Nodes · 🌐 Servers\n"
            "👤 Users · 🛡 Roles · 🪺 Nests · 🥚 Eggs\n"
            "📁 Mounts · 🗄 DB Hosts · ⚡ Manage"
        ),
        inline=True,
    )
    e.set_footer(text=FOOTER_TEXT)
    return e


def _section_embed(key: str) -> discord.Embed:
    emoji, title, color, lines = SECTIONS[key]
    e = discord.Embed(
        title=f"{emoji} {title}",
        description="\n".join(lines),
        color=color,
        timestamp=datetime.datetime.now(datetime.timezone.utc),
    )
    e.set_footer(text=f"{title} · {FOOTER_TEXT}")
    return e


class HelpSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Home", value="home", emoji="📖", description="Overview & quick start"),
            discord.SelectOption(label="Nodes", value="nodes", emoji="🖥️", description="9 node commands"),
            discord.SelectOption(label="Servers", value="servers", emoji="🌐", description="10 server commands"),
            discord.SelectOption(label="Users", value="users", emoji="👤", description="7 user commands"),
            discord.SelectOption(label="Roles", value="roles", emoji="🛡️", description="5 role commands"),
            discord.SelectOption(label="Nests / Tags", value="nests", emoji="🪺", description="4 nest commands"),
            discord.SelectOption(label="Eggs", value="eggs", emoji="🥚", description="3 egg commands"),
            discord.SelectOption(label="Mounts", value="mounts", emoji="📁", description="8 mount commands"),
            discord.SelectOption(label="Database Hosts", value="dbhosts", emoji="🗄️", description="6 DB host commands"),
            discord.SelectOption(label="Live Control", value="manage", emoji="⚡", description="/manage · /manage-your"),
        ]
        super().__init__(placeholder="Select a command section…", options=options, min_values=1, max_values=1)

    async def callback(self, interaction: discord.Interaction):
        key = self.values[0]
        embed = _home_embed() if key == "home" else _section_embed(key)
        await interaction.response.edit_message(embed=embed, view=self.view)


class HelpView(discord.ui.View):
    def __init__(self, owner_id: int):
        super().__init__(timeout=180)
        self.owner_id = owner_id
        self.add_item(HelpSelect())

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("This help menu is not yours — run `/help`.", ephemeral=True)
            return False
        return True


class HelpCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="help", description="Browse every command by section")
    async def help_cmd(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            embed=_home_embed(),
            view=HelpView(interaction.user.id),
            ephemeral=True,
        )


async def setup(bot):
    await bot.add_cog(HelpCog(bot))
