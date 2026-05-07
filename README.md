# AC Time Attack Bot

A Discord leaderboard bot for Assetto Corsa practice-session time attack events.

The idea is simple: keep an AC practice server running when you want people driving, then have Discord show the best valid laps. For development, we can fake the laps locally so you do not need to leave the server laptop on while building the bot.

## What Works Now

- Stores events, drivers, and lap times in SQLite.
- Provides a CLI for local testing.
- Provides a Discord slash-command bot.
- Tracks each driver's best valid lap per event.
- Includes tests, lint config, VS Code recommendations, and GitHub Actions CI.

## How The Full Thing Should Work

The end goal is:

```text
Assetto Corsa practice server
        |
Lap watcher
        |
Leaderboard database
        |
Discord bot
```

For now, the lap watcher is just manual submission through the CLI or Discord. That is deliberate: it lets us get the event flow and leaderboard looking good before we wire it into Content Manager / the dedicated server.

Only practice sessions are in scope. No race results, no qualifying formats, no pit strategy weirdness. Just clean hot laps.

## Requirements

- Python 3.11 or newer
- A Discord application and bot token
- VS Code with the recommended extensions in `.vscode/extensions.json`

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Edit `.env` and add your Discord bot token.

## Test Without Discord

```powershell
ac-time-attack init-db
ac-time-attack create-event --name "GT3 at Spa" --track spa --layout default --car-class GT3 --activate
ac-time-attack record-lap --driver "Danny" --car "bmw_z4_gt3" --time 2:18.456
ac-time-attack leaderboard
```

## Run The Discord Bot

```powershell
ac-time-attack-bot
```

Slash commands:

- `/event_create` creates and activates a practice time attack event.
- `/event_active` shows the current active event.
- `/lap_submit` records a manual lap for development and testing.
- `/leaderboard` shows the current event leaderboard.
- `/pb` shows a best lap by display name, or your own manual Discord submissions.

## Hosting Notes

You do not need the same machine to run everything forever.

- Run the Discord bot on your PC while developing.
- Later, host the bot on a cheap VPS or app platform.
- Keep SQLite for early development, then move to Postgres if the server grows.
- Run the AC practice server only when needed during development.
- For true 24/7 driving, use the dedicated laptop or rent AC server hosting.

There is a short Content Manager note in [docs/content-manager-practice-server.md](docs/content-manager-practice-server.md).

For 24/7 bot hosting notes, see [docs/hosting-24-7.md](docs/hosting-24-7.md).
For what the SQLite database stores, see [docs/database.md](docs/database.md).

## Putting It On GitHub

1. Open this folder in GitHub Desktop.
2. Create a new repository from the folder.
3. Choose public visibility.
4. Push to GitHub.

After the first push, GitHub Actions will run the test suite automatically.
