# Content Manager Practice Server

For this project, the server should be boring in a good way: drivers join, run laps, leave, come back later, and the bot keeps the best times.

## Starter Session Settings

In Content Manager, start with something like this:

- Pickup mode on.
- Loop mode on.
- Booking off.
- Qualifying off.
- Race off.
- Practice on.
- Practice length set to something reasonable, like 2 hours, then let loop mode restart it.

That keeps the server close to a public hotlap lobby. AssettoServer's beginner guide gives the same general advice for practice-only servers: use Pickup + Loop, turn off Booking/Qualifying/Race, and avoid silly huge practice lengths because they can cause problems.

Source: [AssettoServer Beginner's Guide](https://assettoserver.org/docs/0.0.53/thebeginnersguide)

## Event Rules To Lock Down

Before opening an event, decide:

- Track and layout.
- Allowed car or car class.
- Weather.
- Grip level.
- Assists.
- Whether setup changes are allowed.

The bot can store any lap people submit during development, but the real AC integration should only publish valid laps to the leaderboard.

## Hosting Without Leaving Your Laptop On

For development, you can run the bot and fake laps from your PC. No server laptop needed.

For public driving, the AC server has to run somewhere while people are joining. Your options are:

- Dedicated laptop at home.
- Rented Assetto Corsa game server.
- VPS or dedicated server if you want more control.

The Discord bot can live somewhere else, so the laptop does not have to be responsible for every part of the project forever.

