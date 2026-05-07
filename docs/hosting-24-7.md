# Running The Bot 24/7

The Discord bot can run 24/7 even when the Assetto Corsa server is offline. That is nice because the bot can keep showing leaderboards, and the AC server only needs to be on when people are actually driving.

## Easy Development Setup

Run it on your PC while building:

```powershell
.\scripts\run-bot.ps1
```

Close the terminal when you want to stop it.

## Home 24/7 Setup

If you want the bot to run from a Windows machine at home, use Task Scheduler later. There is a helper script in `scripts/register-windows-startup-task.ps1`, but read it before running it.

That approach is fine for testing, but the machine still needs to stay awake.

## Better Public Setup

For the public version, host only the Discord bot somewhere small and cheap:

- A tiny VPS.
- A Docker-capable app host.
- A spare always-on machine.

Keep the AC practice server separate. It can be your laptop, rented AC hosting, or a VPS/dedicated box if you go that route.

## Important Bit

Whatever hosts the bot needs:

- Python 3.11 or newer, or Docker.
- The `.env` values set.
- A persistent `data` folder if using SQLite.

If the host wipes the `data` folder on restart, the leaderboard goes with it.

