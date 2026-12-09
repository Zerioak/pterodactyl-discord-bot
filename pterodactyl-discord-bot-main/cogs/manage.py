"""
cogs/manage.py — /manage with live CPU · RAM · Disk %
Uses PTERODACTYL_CLIENT_KEY (admin account Client key).
"""
from __future__ import annotations

import datetime
from typing import Dict, Optional, Tuple

import discord
from discord import app_commands
from discord.ext import commands

from api_client import ClientAPI, PterodactylError
from config import PTERODACTYL_URL, PTERODACTYL_CLIENT_KEY, Colors, FOOTER_TEXT
from cogs.utils import is_owner, trunc


def _bytes(n) -> str:
    try:
        v = int(n)
    except (TypeError, ValueError):
        return "—"
    for u, d in (("GB", 1024**3), ("MB", 1024**2), ("KB", 1024)):
        if v >= d:
            return f"{v / d:.1f} {u}"
    return f"{v} B"


def _pct(used, limit) -> Optional[float]:
    try:
        u, lim = float(used), float(limit)
        if lim <= 0:
            return None
        return max(0.0, min(100.0, (u / lim) * 100.0))
    except (TypeError, ValueError):
        return None


def _bar(pct: Optional[float], width: int = 10) -> str:
    if pct is None:
        return "▯" * width
    filled = max(0, min(width, int(round((pct / 100.0) * width))))
    return "█" * filled + "░" * (width - filled)


def _state_emoji(state: str) -> str:
    s = (state or "").lower()
    return {
        "running": "🟢",
        "starting": "🟡",
        "stopping": "🟠",
        "offline": "⚫",
        "installing": "🔵",
    }.get(s, "⚪")


def _resource_fields(resources: Optional[Dict], limits: Optional[Dict] = None) -> Tuple[str, str, str, str]:
    state = "unknown"
    cpu_line, ram_line, disk_line = "CPU —", "RAM —", "Disk —"
    limits = limits or {}
    mem_limit = limits.get("memory")
    disk_limit = limits.get("disk")

    if not resources:
        return state, cpu_line, ram_line, disk_line

    ra = resources.get("attributes", resources) or {}
    state = ra.get("current_state") or state
    res = ra.get("resources") or {}

    cpu_abs = res.get("cpu_absolute")
    if cpu_abs is not None:
        try:
            cpu_pct = float(cpu_abs)
            cpu_line = f"**{cpu_pct:.1f}%**\n`{_bar(cpu_pct)}`"
        except (TypeError, ValueError):
            pass

    mem_bytes = res.get("memory_bytes")
    mem_lim_bytes = None
    if mem_limit is not None:
        try:
            mem_lim_bytes = int(float(mem_limit) * 1024 * 1024)
        except (TypeError, ValueError):
            pass
    mem_pct = _pct(mem_bytes, mem_lim_bytes) if mem_lim_bytes else None
    if mem_bytes is not None:
        if mem_pct is not None:
            ram_line = f"**{_bytes(mem_bytes)}** / {_bytes(mem_lim_bytes)} (**{mem_pct:.0f}%**)\n`{_bar(mem_pct)}`"
        else:
            ram_line = f"**{_bytes(mem_bytes)}**"

    disk_bytes = res.get("disk_bytes")
    disk_lim_bytes = None
    if disk_limit is not None:
        try:
            disk_lim_bytes = int(float(disk_limit) * 1024 * 1024)
        except (TypeError, ValueError):
            pass
    disk_pct = _pct(disk_bytes, disk_lim_bytes) if disk_lim_bytes else None
    if disk_bytes is not None:
        if disk_pct is not None:
            disk_line = f"**{_bytes(disk_bytes)}** / {_bytes(disk_lim_bytes)} (**{disk_pct:.0f}%**)\n`{_bar(disk_pct)}`"
        else:
            disk_line = f"**{_bytes(disk_bytes)}**"

    return state, cpu_line, ram_line, disk_line


def build_server_embed(name: str, ident: str, resources: Optional[Dict], limits: Optional[Dict] = None) -> discord.Embed:
    state, cpu_line, ram_line, disk_line = _resource_fields(resources, limits)
    emoji = _state_emoji(state)
    color = getattr(Colors, "SUCCESS", discord.Color.green()) if (state or "").lower() == "running" else getattr(Colors, "SERVERS", discord.Color.blue())
    if (state or "").lower() in ("offline", "stopped"):
        color = getattr(Colors, "WARNING", discord.Color.orange())

    e = discord.Embed(
        title=f"{emoji} {name}",
        description=f"Identifier · `{ident}`\nStatus · **{state}**",
        color=color,
        timestamp=datetime.datetime.now(datetime.timezone.utc),
    )
    e.add_field(name="CPU", value=cpu_line, inline=True)
    e.add_field(name="Memory", value=ram_line, inline=True)
    e.add_field(name="Disk", value=disk_line, inline=True)
    e.set_footer(text=FOOTER_TEXT)
    return e


def _client() -> ClientAPI:
    if not PTERODACTYL_CLIENT_KEY:
        raise PterodactylError(401, "`PTERODACTYL_CLIENT_KEY` is not set in `.env`.")
    return ClientAPI(PTERODACTYL_CLIENT_KEY, PTERODACTYL_URL)


class PowerView(discord.ui.View):
    def __init__(self, owner_id: int, ident: str, name: str = ""):
        super().__init__(timeout=300)
        self.owner_id = owner_id
        self.ident = ident
        self.name = name or ident

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("Not your controls.", ephemeral=True)
            return False
        return True

    async def _power(self, interaction: discord.Interaction, signal: str, label: str):
        await interaction.response.defer(ephemeral=True)
        client = _client()
        try:
            servers = await client.list_servers()
            idents = {
                (s.get("attributes") or {}).get("identifier")
                or ((s.get("attributes") or {}).get("uuid") or "")[:8]
                for s in servers
            }
            if self.ident not in idents:
                await interaction.followup.send("Server no longer visible on the Client key.", ephemeral=True)
                return
            await client.send_power(self.ident, signal)
            resources = None
            limits = {}
            try:
                resources = await client.get_resources(self.ident)
            except PterodactylError:
                pass
            for s in servers:
                a = s.get("attributes") or {}
                i = a.get("identifier") or (a.get("uuid") or "")[:8]
                if i == self.ident:
                    limits = a.get("limits") or {}
                    self.name = a.get("name") or self.name
                    break
            embed = build_server_embed(self.name, self.ident, resources, limits)
            embed.description = (embed.description or "") + f"\n\n✅ **{label}** sent"
            await interaction.followup.send(
                embed=embed,
                view=PowerView(self.owner_id, self.ident, self.name),
                ephemeral=True,
            )
        except PterodactylError as e:
            await interaction.followup.send(
                embed=discord.Embed(title="❌ Power action failed", description=e.message, color=getattr(Colors, "ERROR", discord.Color.red())),
                ephemeral=True,
            )
        finally:
            await client.close()

    @discord.ui.button(label="Start", style=discord.ButtonStyle.success, emoji="▶️")
    async def start(self, i: discord.Interaction, b: discord.ui.Button):
        await self._power(i, "start", "Start")

    @discord.ui.button(label="Stop", style=discord.ButtonStyle.secondary, emoji="⏹️")
    async def stop(self, i: discord.Interaction, b: discord.ui.Button):
        await self._power(i, "stop", "Stop")

    @discord.ui.button(label="Restart", style=discord.ButtonStyle.primary, emoji="🔄")
    async def restart(self, i: discord.Interaction, b: discord.ui.Button):
        await self._power(i, "restart", "Restart")

    @discord.ui.button(label="Kill", style=discord.ButtonStyle.danger, emoji="☠️")
    async def kill(self, i: discord.Interaction, b: discord.ui.Button):
        await self._power(i, "kill", "Kill")

    @discord.ui.button(label="Refresh", style=discord.ButtonStyle.blurple, emoji="📊")
    async def refresh(self, interaction: discord.Interaction, b: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        client = _client()
        try:
            servers = await client.list_servers()
            limits = {}
            for s in servers:
                a = s.get("attributes") or {}
                i = a.get("identifier") or (a.get("uuid") or "")[:8]
                if i == self.ident:
                    limits = a.get("limits") or {}
                    self.name = a.get("name") or self.name
                    break
            resources = await client.get_resources(self.ident)
            embed = build_server_embed(self.name, self.ident, resources, limits)
            await interaction.followup.send(
                embed=embed,
                view=PowerView(self.owner_id, self.ident, self.name),
                ephemeral=True,
            )
        except PterodactylError as e:
            await interaction.followup.send(
                embed=discord.Embed(title="❌ Refresh failed", description=e.message, color=getattr(Colors, "ERROR", discord.Color.red())),
                ephemeral=True,
            )
        finally:
            await client.close()


class ManageCog(commands.Cog, name="Manage"):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="manage", description="Live power controls + CPU / RAM / Disk (admin Client key)")
    @is_owner()
    async def manage(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        if not PTERODACTYL_CLIENT_KEY:
            await interaction.followup.send(
                embed=discord.Embed(
                    title="⚠️ Client key missing",
                    description="Set **`PTERODACTYL_CLIENT_KEY`** (`ptlc_`) in `.env` (admin account).",
                    color=getattr(Colors, "WARNING", discord.Color.orange()),
                ),
                ephemeral=True,
            )
            return
        client = _client()
        try:
            servers = await client.list_servers()
        except PterodactylError as e:
            await interaction.followup.send(
                embed=discord.Embed(title="❌ Client API error", description=e.message, color=getattr(Colors, "ERROR", discord.Color.red())),
                ephemeral=True,
            )
            return
        finally:
            await client.close()

        if not servers:
            await interaction.followup.send(
                embed=discord.Embed(title="🎮 Manage", description="No servers visible to the Client key.", color=getattr(Colors, "WARNING", discord.Color.orange())),
                ephemeral=True,
            )
            return

        opts = []
        for s in servers[:25]:
            a = s.get("attributes") or {}
            ident = a.get("identifier") or (a.get("uuid") or "")[:8]
            opts.append(discord.SelectOption(label=trunc(a.get("name", "Server"), 80), value=ident, description=ident))

        owner_id = interaction.user.id
        view = discord.ui.View(timeout=180)
        sel = discord.ui.Select(placeholder="Choose a server…", options=opts)

        async def on_sel(inter: discord.Interaction):
            if inter.user.id != owner_id:
                await inter.response.send_message("Not your menu.", ephemeral=True)
                return
            await inter.response.defer(ephemeral=True)
            await self._show(inter, owner_id, sel.values[0])

        sel.callback = on_sel
        view.add_item(sel)

        e = discord.Embed(
            title="🎮 Manage Servers",
            description=f"**{len(servers)}** server(s).\nSelect one for **CPU · RAM · Disk** and power controls.",
            color=getattr(Colors, "SERVERS", discord.Color.green()),
            timestamp=datetime.datetime.now(datetime.timezone.utc),
        )
        e.set_footer(text=FOOTER_TEXT)
        await interaction.followup.send(embed=e, view=view, ephemeral=True)

    async def _show(self, interaction: discord.Interaction, owner_id: int, ident: str):
        client = _client()
        try:
            servers = await client.list_servers()
            target = None
            for s in servers:
                a = s.get("attributes") or {}
                i = a.get("identifier") or (a.get("uuid") or "")[:8]
                if i == ident:
                    target = s
                    break
            if not target:
                await interaction.followup.send("Server not accessible.", ephemeral=True)
                return
            a = target.get("attributes") or {}
            limits = a.get("limits") or {}
            resources = None
            try:
                resources = await client.get_resources(ident)
            except PterodactylError:
                pass
            name = a.get("name") or ident
            embed = build_server_embed(name, ident, resources, limits)
            await interaction.followup.send(embed=embed, view=PowerView(owner_id, ident, name), ephemeral=True)
        except PterodactylError as ex:
            await interaction.followup.send(
                embed=discord.Embed(title="❌ Error", description=ex.message, color=getattr(Colors, "ERROR", discord.Color.red())),
                ephemeral=True,
            )
        finally:
            await client.close()


async def setup(bot):
    await bot.add_cog(ManageCog(bot))
