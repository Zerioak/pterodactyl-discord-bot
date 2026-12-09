"""
cogs/manage_your.py — User submits personal Client key; live CPU/RAM/Disk + power.
"""
from __future__ import annotations

import datetime
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

from api_client import ClientAPI, PterodactylError
from config import PTERODACTYL_URL, Colors, FOOTER_TEXT
from cogs.utils import trunc
from cogs.manage import build_server_embed, PowerView as _BasePowerView

try:
    import credentials_db as creds
except Exception:
    creds = None


class PersonalPowerView(_BasePowerView):
    """Power view that uses a personal Client key instead of env key."""

    def __init__(self, owner_id: int, ident: str, name: str, api_key: str):
        super().__init__(owner_id, ident, name)
        self.api_key = api_key

    async def _power(self, interaction: discord.Interaction, signal: str, label: str):
        await interaction.response.defer(ephemeral=True)
        client = ClientAPI(self.api_key, PTERODACTYL_URL)
        try:
            servers = await client.list_servers()
            idents = {
                (s.get("attributes") or {}).get("identifier")
                or ((s.get("attributes") or {}).get("uuid") or "")[:8]
                for s in servers
            }
            if self.ident not in idents:
                await interaction.followup.send("Server no longer on this key.", ephemeral=True)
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
                view=PersonalPowerView(self.owner_id, self.ident, self.name, self.api_key),
                ephemeral=True,
            )
        except PterodactylError as e:
            await interaction.followup.send(
                embed=discord.Embed(title="❌ Power action failed", description=e.message, color=getattr(Colors, "ERROR", discord.Color.red())),
                ephemeral=True,
            )
        finally:
            await client.close()

    @discord.ui.button(label="Refresh", style=discord.ButtonStyle.blurple, emoji="📊", row=1)
    async def refresh(self, interaction: discord.Interaction, b: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)
        client = ClientAPI(self.api_key, PTERODACTYL_URL)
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
                view=PersonalPowerView(self.owner_id, self.ident, self.name, self.api_key),
                ephemeral=True,
            )
        except PterodactylError as e:
            await interaction.followup.send(
                embed=discord.Embed(title="❌ Refresh failed", description=e.message, color=getattr(Colors, "ERROR", discord.Color.red())),
                ephemeral=True,
            )
        finally:
            await client.close()


class KeyModal(discord.ui.Modal, title="Your Client API Key"):
    key = discord.ui.TextInput(
        label="Client API Key (ptlc_)",
        placeholder="ptlc_…",
        style=discord.TextStyle.short,
        required=True,
        max_length=200,
    )

    def __init__(self, cog: "ManageYourCog"):
        super().__init__()
        self.cog = cog

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        key = str(self.key.value).strip()
        if not key.startswith("ptlc_"):
            await interaction.followup.send("Key must start with `ptlc_`.", ephemeral=True)
            return
        client = ClientAPI(key, PTERODACTYL_URL)
        try:
            ok, account, err = await client.validate_key()
            if not ok:
                await interaction.followup.send(f"❌ Invalid key: {err}", ephemeral=True)
                return
            if creds is not None:
                try:
                    creds.save_key(interaction.user.id, key)
                except Exception:
                    pass
            await self.cog._open_dashboard(interaction, key)
        except PterodactylError as e:
            await interaction.followup.send(f"❌ {e.message}", ephemeral=True)
        finally:
            await client.close()


class ManageYourCog(commands.Cog, name="ManageYour"):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="manage-your", description="Manage YOUR servers with a personal Client key + live stats")
    async def manage_your(self, interaction: discord.Interaction):
        key = None
        if creds is not None:
            try:
                key = creds.get_key(interaction.user.id)
            except Exception:
                key = None
        if key:
            await interaction.response.defer(ephemeral=True)
            await self._open_dashboard(interaction, key)
            return
        await interaction.response.send_modal(KeyModal(self))

    async def _open_dashboard(self, interaction: discord.Interaction, key: str):
        client = ClientAPI(key, PTERODACTYL_URL)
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
                embed=discord.Embed(title="🎮 Manage Your Servers", description="No servers on this Client key.", color=getattr(Colors, "WARNING", discord.Color.orange())),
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
            await self._show(inter, owner_id, sel.values[0], key)

        sel.callback = on_sel
        view.add_item(sel)

        e = discord.Embed(
            title="🎮 Manage Your Servers",
            description=f"**{len(servers)}** server(s) on your Client key.\nSelect one for **CPU · RAM · Disk** and power controls.",
            color=getattr(Colors, "SERVERS", discord.Color.green()),
            timestamp=datetime.datetime.now(datetime.timezone.utc),
        )
        e.set_footer(text=FOOTER_TEXT)
        if interaction.response.is_done():
            await interaction.followup.send(embed=e, view=view, ephemeral=True)
        else:
            await interaction.response.send_message(embed=e, view=view, ephemeral=True)

    async def _show(self, interaction: discord.Interaction, owner_id: int, ident: str, key: str):
        client = ClientAPI(key, PTERODACTYL_URL)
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
            await interaction.followup.send(
                embed=embed,
                view=PersonalPowerView(owner_id, ident, name, key),
                ephemeral=True,
            )
        except PterodactylError as ex:
            await interaction.followup.send(
                embed=discord.Embed(title="❌ Error", description=ex.message, color=getattr(Colors, "ERROR", discord.Color.red())),
                ephemeral=True,
            )
        finally:
            await client.close()


async def setup(bot):
    await bot.add_cog(ManageYourCog(bot))
