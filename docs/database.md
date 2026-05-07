# Database

The app starts with SQLite because it is easy to run locally and easy to move around.

The database lives at `data/time_attack.sqlite3` by default. That file is ignored by Git, so real leaderboard data does not get pushed to GitHub by accident.

## What It Stores

`events`

- Event name, like `GT3 at Spa`.
- Track and layout.
- Car class.
- Status: draft, active, or archived.
- Created time.

`drivers`

- Display name shown on the leaderboard.
- Optional Steam GUID.
- Optional Discord ID.

The public leaderboard should show the display name. Once real AC laps are coming in, the Steam GUID is the useful behind-the-scenes ID because it keeps a driver stable even if they change their name.

Discord linking is not required. Discord ID is only handy for manual Discord submissions and optional commands like "show my PB".

`laps`

- Event.
- Driver.
- Car.
- Lap time in milliseconds.
- Valid or invalid.
- Source, like manual CLI, manual Discord, or future AC server watcher.
- Recorded time.
- Optional notes and raw payload for debugging later.

## Display Names

For real server laps, the plan is:

```text
Steam display name -> shown on Discord
Steam GUID         -> used quietly to group that driver's laps
```

If two people have the same display name, the Steam GUID will still separate them once the AC integration is in place.

