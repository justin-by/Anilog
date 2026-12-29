from flask import Blueprint
from app.anilist import AniListError
from app.anime_store import get_anime

character_routes = Blueprint('character', __name__)


# Find all characters of an anime based on animeId
@character_routes.route('/anime/<int:animeId>')
def anime_characters(animeId):
    try:
        _, characters = get_anime(animeId)
    except AniListError:
        characters = []
    return {'characters': characters}
