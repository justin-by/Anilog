"""
Finds anime on AniList first, then in our own database if AniList is down.
"""
import logging

from app import anilist
from app.models import Anime, Character, db

LARGEST_ID = 2 ** 31 - 1
logger = logging.getLogger(__name__)


def find_anime(title=None, genre=None, year=None, season=None):
    filters = {'title': title, 'genre': genre, 'year': year, 'season': season}
    try:
        return anilist.browse(**filters)
    except anilist.AniListError as error:
        logger.warning('Using saved shows: %s', error)
        return _find_saved(**filters)


def get_anime(anime_id):
    """Get (anime, characters). Raises AniListError if it isn't anywhere."""
    if anime_id > LARGEST_ID:
        raise anilist.AniListNotFound('Not a real ID')
    try:
        return anilist.get_anime(anime_id)
    except anilist.AniListError:
        saved = Anime.query.get(anime_id)
        if not saved:
            raise
        characters = Character.query.filter_by(animeId=anime_id).all()
        return saved.to_dict(), [character.to_dict() for character in characters]


def save_anime(anime_id):
    """
    Watchlists and reviews point to a row in our database, so save the show the
    first time someone uses it. Raises AniListError if it can't be found.
    """
    if anime_id > LARGEST_ID:
        raise anilist.AniListNotFound('Not a real ID')
    if not Anime.query.get(anime_id):
        anime, _ = anilist.get_anime(anime_id)
        db.session.add(Anime(**anime))
        db.session.commit()


def _find_saved(title, genre, year, season):
    query = Anime.query
    if title:
        # Treat % and _ as plain text, not as wildcards
        text = title.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
        query = query.filter(
            Anime.title.ilike(f'%{text}%', escape='\\')
            | Anime.japTitle.ilike(f'%{text}%', escape='\\'))
    if genre:
        query = query.filter(Anime.genres.contains(genre))
    if year:
        query = query.filter_by(year=year)
    if season:
        query = query.filter_by(season=season)
    query = query.order_by(Anime.popularity.desc().nullslast()).limit(anilist.RESULTS_PER_PAGE)
    return [anime.to_dict() for anime in query]
