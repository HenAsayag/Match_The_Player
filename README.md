# Match The Player

A football matching game built with Python and Pygame: a player card appears, and you match it to the club where that player spent the most time. It covers four Israeli Premier League clubs.

**Play it online:** https://matchtheplayer.itch.io/match-the-player

![Match The Player](Screenshot3.png)

## Features

- **Three difficulty levels:** Easy, Hard and Impossible
- **High scores** for each level
- **On-screen keyboard** for entering your name on any device
- **Music and sound effects**, with a mute button
- **Works on desktop and mobile browsers**

The game interface is in Hebrew.

## Screenshots

| Gameplay | Main menu | Level select |
|---|---|---|
| ![Gameplay](Screenshot2.png) | ![Main menu](Screenshot4.png) | ![Level select](Screenshot1.png) |

## Run locally

Requires Python 3.8 or newer.

```bash
git clone https://github.com/HenAsayag/Match_The_Player.git
cd Match_The_Player
pip install pygame requests
python main.py
```

High scores are stored in GitHub Gists. To enable them, set the three gist URLs and a token in the `HIGH SCORES` section of `main.py`.

The web version is built with [Pygbag](https://pypi.org/project/pygbag/).

## Project structure

| Path | Contents |
|---|---|
| `main.py` | The game |
| `images/`, `sounds/` | Player images and audio |
| `player_data.json` | Player data |
| `WikipediaTest.py`, `PHOTO_LOGO.py` | Data and image collection scripts (`WikipediaTest.py` needs `GOOGLE_API_KEYS`) |
