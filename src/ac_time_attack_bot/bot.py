from __future__ import annotations

from typing import Any

import discord
from discord import app_commands
from discord.ext import commands

from ac_time_attack_bot.storage import LeaderboardStore
from ac_time_attack_bot.time_utils import LapTimeParseError, format_lap_time, parse_lap_time


class TimeAttackBot(commands.Bot):
    def __init__(self, store: LeaderboardStore, guild_id: int | None = None) -> None:
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)
        self.store = store
        self.guild_id = guild_id

    async def setup_hook(self) -> None:
        self.store.initialize()
        if self.guild_id:
            guild = discord.Object(id=self.guild_id)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
            return
        await self.tree.sync()

    async def on_ready(self) -> None:
        user = self.user.name if self.user else "unknown"
        print(f"Logged in as {user}")


def build_bot(store: LeaderboardStore, guild_id: int | None = None) -> TimeAttackBot:
    bot = TimeAttackBot(store, guild_id=guild_id)

    @bot.tree.command(
        name="event_create",
        description="Create and activate a practice time attack event.",
    )
    @app_commands.default_permissions(manage_guild=True)
    @app_commands.describe(
        name="Event name, such as GT3 at Spa",
        track="AC track ID or readable track name",
        layout="Track layout, or default",
        car_class="Car class, such as GT3 or MX5 Cup",
    )
    async def event_create(
        interaction: discord.Interaction,
        name: str,
        track: str,
        layout: str = "default",
        car_class: str = "Open",
    ) -> None:
        event = store.create_event(
            name=name,
            track=track,
            layout=layout,
            car_class=car_class,
            activate=True,
        )
        await interaction.response.send_message(
            "Created and activated practice event "
            f"**{event.name}** on `{event.track}/{event.layout}`.",
            ephemeral=True,
        )

    @bot.tree.command(name="event_active", description="Show the current active time attack event.")
    async def event_active(interaction: discord.Interaction) -> None:
        event = store.get_active_event()
        if not event:
            await interaction.response.send_message("No active event yet.", ephemeral=True)
            return

        embed = discord.Embed(title=event.name, color=discord.Color.brand_green())
        embed.add_field(name="Track", value=f"{event.track} / {event.layout}", inline=True)
        embed.add_field(name="Class", value=event.car_class, inline=True)
        embed.add_field(name="Status", value=event.status, inline=True)
        await interaction.response.send_message(embed=embed)

    @bot.tree.command(name="lap_submit", description="Submit a manual lap for development/testing.")
    @app_commands.describe(
        lap_time="Lap time like 1:23.456",
        car="AC car ID or readable car name",
        driver_name="Steam or in-game display name to show on the leaderboard",
        steam_guid="Optional Steam GUID if you have it",
        notes="Optional admin/debug notes",
    )
    async def lap_submit(
        interaction: discord.Interaction,
        lap_time: str,
        car: str,
        driver_name: str | None = None,
        steam_guid: str | None = None,
        notes: str | None = None,
    ) -> None:
        event = store.get_active_event()
        if not event:
            await interaction.response.send_message(
                "No active event. Ask an admin to create one with `/event_create`.",
                ephemeral=True,
            )
            return

        try:
            lap_ms = parse_lap_time(lap_time)
        except LapTimeParseError as exc:
            await interaction.response.send_message(str(exc), ephemeral=True)
            return

        display_name = driver_name or interaction.user.display_name
        lap = store.record_lap(
            event_id=event.id,
            driver_name=display_name,
            car=car,
            lap_ms=lap_ms,
            discord_id=str(interaction.user.id),
            steam_guid=steam_guid,
            valid=True,
            source="manual_discord",
            notes=notes,
        )
        await interaction.response.send_message(
            f"Recorded **{format_lap_time(lap.lap_ms)}** for **{display_name}** in `{car}`.",
            ephemeral=True,
        )

    @bot.tree.command(name="leaderboard", description="Show the current active event leaderboard.")
    @app_commands.describe(limit="Number of leaderboard rows to show, max 25")
    async def leaderboard(interaction: discord.Interaction, limit: int = 10) -> None:
        event = store.get_active_event()
        if not event:
            await interaction.response.send_message("No active event yet.", ephemeral=True)
            return

        limit = max(1, min(limit, 25))
        entries = store.leaderboard(event.id, limit=limit)
        if not entries:
            await interaction.response.send_message(
                f"No laps recorded for **{event.name}** yet.",
                ephemeral=True,
            )
            return

        embed = discord.Embed(title=f"{event.name} Leaderboard", color=discord.Color.blurple())
        embed.description = _format_leaderboard(entries)
        embed.set_footer(text=f"{event.track} / {event.layout} | {event.car_class}")
        await interaction.response.send_message(embed=embed)

    @bot.tree.command(name="pb", description="Show a driver's best lap in the active event.")
    @app_commands.describe(
        driver_name="Steam or in-game display name. Leave blank for your manual laps."
    )
    async def pb(interaction: discord.Interaction, driver_name: str | None = None) -> None:
        event = store.get_active_event()
        if not event:
            await interaction.response.send_message("No active event yet.", ephemeral=True)
            return

        best = store.driver_best_lap(
            event.id,
            discord_id=None if driver_name else str(interaction.user.id),
            driver_name=driver_name,
        )
        if not best:
            target = driver_name or "you"
            await interaction.response.send_message(
                f"No personal best found for **{target}** in **{event.name}**.",
                ephemeral=True,
            )
            return

        owner = best.driver_name if driver_name else "Your"
        await interaction.response.send_message(
            f"{owner} PB for **{event.name}** is **{format_lap_time(best.lap_ms)}** "
            f"in `{best.car}`.",
            ephemeral=True,
        )

    @bot.tree.error
    async def on_app_command_error(
        interaction: discord.Interaction,
        error: app_commands.AppCommandError,
    ) -> None:
        message = _command_error_message(error)
        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
            return
        await interaction.response.send_message(message, ephemeral=True)

    return bot


def _format_leaderboard(entries: list[Any]) -> str:
    fastest = entries[0].lap_ms
    lines: list[str] = []
    for position, entry in enumerate(entries, start=1):
        gap = entry.lap_ms - fastest
        gap_text = "leader" if gap == 0 else f"+{gap / 1000:.3f}s"
        lines.append(
            f"`{position:>2}.` **{entry.driver_name}** - "
            f"`{format_lap_time(entry.lap_ms)}` - `{entry.car}` ({gap_text})"
        )
    return "\n".join(lines)


def _command_error_message(error: app_commands.AppCommandError) -> str:
    if isinstance(error, app_commands.MissingPermissions):
        return "You need Manage Server permission to use that command."
    return f"Command failed: {error}"
