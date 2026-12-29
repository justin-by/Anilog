# Anilog

![Anilog logo](https://i.imgur.com/YTjOfAs.jpg)

Anilog is a full stack web app for discovering anime and keeping a personal watchlist. It shows current and upcoming shows with live data from the [AniList API](https://docs.anilist.co).

**Live site:** https://anilog-app.onrender.com

Press **Login**, then **Demo** to look around without making an account. The site runs on a free server that goes to sleep, so the first load can take about a minute.

## Features

- Browse anime from 1990 through next year's upcoming shows
- Search by title and combine it with genre, year and season
- See trailers, characters, rankings and details for each show
- Track shows as Watched, Watching or Plan to Watch, with a score
- Write, edit and delete your own reviews
- Create an account and upload an avatar

![Browsing and filtering anime](https://i.imgur.com/lX7xmAE.gif)

![Organizing a personal list](https://i.imgur.com/HeK4pl6.gif)

## Built with

| Part | Tools |
| --- | --- |
| Frontend | React, Redux |
| Backend | Python, Flask, SQLAlchemy |
| Database | PostgreSQL on Neon |
| Outside services | AniList GraphQL API, AWS S3 |
| Hosting | Docker on Render |
| Tests | pytest |

## How the live data works

```
React  ->  Flask  ->  recent answers in memory  ->  AniList API
                                                     |
                                     if it's down    v
                                                PostgreSQL
```

1. React sends the filters to Flask.
2. Flask reuses the answer if the same search was made in the last three hours. This keeps the app under AniList's rate limit.
3. If not, Flask asks AniList with a GraphQL query and converts the answer to the format the pages use.
4. If AniList is down or asks the app to slow down, Flask stops calling it for a short time and shows anime saved in the database.

A live show is only saved to the database when someone adds it to a list or reviews it. The main code is in [`app/anilist.py`](app/anilist.py) and [`app/anime_store.py`](app/anime_store.py).

## Security

- Passwords are hashed and checked at login
- Users can only change their own profile, list and reviews
- Descriptions from the API are cleaned before they are shown as HTML

## Tests

The tests use a temporary database and fake API answers, so they never touch real data.

```bash
pip install -r requirements.txt -r dev-requirements.txt
python -m pytest
```

They cover login, permissions, filters, caching, rate limits and what happens during an outage. To check the real API, run `python3 scripts/check_anilist.py`.

## Run it locally

You need Python 3.9, Node 16 and PostgreSQL.

1. Create a database and a `.env` file in the main folder:

   ```
   SECRET_KEY=any-long-random-text
   DATABASE_URL=postgresql://user:password@localhost/anilog
   ```

   Avatar uploads also need `S3_BUCKET`, `S3_KEY` and `S3_SECRET`.

2. Start the backend:

   ```bash
   pip install -r requirements.txt -r dev-requirements.txt
   flask db upgrade
   flask seed all
   flask run
   ```

3. In another terminal, start the frontend:

   ```bash
   cd react-app
   npm install
   npm start
   ```

## What I learned

My first version covered every mix of filters with its own set of conditions. Moving to the live API let me replace all of that with one query that only includes the filters someone picks. I also had to plan for things a saved list of shows never had, like rate limits, missing details and outages.

## Credits

Anime data and images come from [AniList](https://anilist.co).
