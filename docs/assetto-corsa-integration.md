# Assetto Corsa Notes

## Scope

This bot is for practice-session time attack. That means:

- Long or repeating Practice sessions.
- Fixed track/layout.
- Fixed allowed cars or car class.
- Best valid lap wins.

Race and qualifying session support can wait. We do not need it for the first useful version.

## Build The Bot First

Do not block the project on the live AC server. Build and test these first:

- Event setup
- Driver identity handling
- Leaderboard formatting
- Discord moderation commands
- Data storage and backups

Then connect a real lap source from the AC server.

## Driver Identity

Show Steam display names on the leaderboard. Do not make people link Steam to Discord just to appear on the board.

Behind the scenes, use Steam GUID once real AC laps are coming in. That keeps the driver stable if they rename themselves, while still letting Discord show the normal Steam/in-game name.

The rough mapping is:

```text
Steam GUID -> Steam display name shown on Discord
```

Discord ID can stay optional for manual submissions and "show my PB" style commands.

## Lap Validity

Only valid laps should count on the public leaderboard. If the AC integration gives us invalid laps too, we can store them for debugging but keep them off the leaderboard.

Useful lap fields:

- Event ID
- Driver name
- Steam GUID
- Optional Discord ID for manual Discord submissions
- Car
- Lap time in milliseconds
- Valid/invalid flag
- Source
- Raw payload for debugging

## Future Ingest Options

- Read result/session files from a Kunos dedicated server folder.
- Add a small AC server UDP listener.
- Use a third-party AC stats tool if it exposes a stable database or API.

The Discord bot should not care where the lap came from. It should just receive a clean lap record and save it.
