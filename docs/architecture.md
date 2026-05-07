# Project Shape

## Right Now

The first version is intentionally small:

- Discord slash commands for server members.
- SQLite storage for events, drivers, and laps.
- A CLI so we can test without a live Discord bot or AC server.
- Steam/in-game display names on the leaderboard.

Manual lap submission is not the final goal. It is just the easiest way to build the leaderboard before the AC server starts feeding us real laps.

## Later

```text
AC practice server
        |
Lap watcher
        |
Leaderboard database
        |
Discord bot
```

The lap watcher should be replaceable. Early versions can read manual submissions or exported results. A later version can listen to server events from the dedicated server.

Practice sessions are the only target for now. Keeping the scope tight should make the bot much easier to finish and actually use.

## Hosting

The Discord bot does not need to live on the same machine as the AC server.

- Local PC during development.
- Dedicated laptop for the AC practice server.
- Cheap VPS or app host for the bot once it is public.

SQLite is the right starting point because it is simple and easy to inspect. If the Discord grows a lot, Postgres is the likely upgrade.
