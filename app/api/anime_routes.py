from flask import Blueprint, request
from app.anilist import SEASONS, AniListError, AniListNotFound
from app.anime_store import find_anime, get_anime

anime_routes = Blueprint('anime', __name__)


def anime_error(error):
    if isinstance(error, AniListNotFound):
        return {'errors': ['Anime not found.']}, 404
    return {'errors': ['Anime info is not available right now. Please try again soon.']}, 503


# Find all anime by season (ex: WINTER/SPRING)
@anime_routes.route('/season=<string:season>')
def anime_by_season(season):
    if season.upper() not in SEASONS:
        return {'errors': ['Season must be winter, spring, summer or fall.']}, 400
    return {'anime': find_anime(season=season.upper())}


@anime_routes.route('/<int:animeId>')
def anime_by_id(animeId):
    try:
        anime, _ = get_anime(animeId)
    except AniListError as error:
        return anime_error(error)
    return {'anime': anime}


# Find anime that match any mix of title, genre, year and season
@anime_routes.route('', methods=['PATCH'])
def filter_anime():
    filters = request.get_json(silent=True)
    if not isinstance(filters, dict):
        filters = {}

    title = filters.get('title') or None
    genre = filters.get('genre') or None
    year = filters.get('year') or None
    season = filters.get('season') or None

    if title is not None and not isinstance(title, str):
        return {'errors': ['Title must be text.']}, 400
    if genre is not None and not isinstance(genre, str):
        return {'errors': ['Genre must be text.']}, 400
    if year is not None and (type(year) is not int or not 1900 <= year <= 2100):
        return {'errors': ['Year must be a number like 2026.']}, 400
    if season is not None and season not in SEASONS:
        return {'errors': ['Season must be WINTER, SPRING, SUMMER or FALL.']}, 400

    title = title.strip()[:100] if title else None
    return {'animes': find_anime(title=title, genre=genre, year=year, season=season)}
