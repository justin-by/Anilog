"""
Loads anime from the AniList API (https://docs.anilist.co).

Results are kept in memory for a few hours so that we stay under AniList's
rate limit. If AniList is down or asks us to slow down, we stop calling it for
a short time. The routes then fall back to the shows saved in our database.
"""
import html
import json
import re
import time
import urllib.error
import urllib.request

API_URL = 'https://graphql.anilist.co'
USER_AGENT = 'Anilog/1.0 (+https://github.com/justin-by/Anilog)'
TIMEOUT_SECONDS = 5
CACHE_SECONDS = 3 * 60 * 60
CACHE_MAX_ITEMS = 300
PAUSE_SECONDS = 60
RESULTS_PER_PAGE = 50

SEASONS = ('WINTER', 'SPRING', 'SUMMER', 'FALL')

MEDIA_FIELDS = '''
    id
    title { romaji native }
    status
    description(asHtml: false)
    trailer { id site }
    coverImage { medium large extraLarge color }
    bannerImage
    season
    seasonYear
    episodes
    popularity
    rankings { rank type allTime }
    genres
    isAdult
'''

BROWSE_QUERY = '''
query ($season: MediaSeason, $seasonYear: Int, $genre: String, $search: String, $sort: [MediaSort], $perPage: Int) {
  Page(page: 1, perPage: $perPage) {
    media(type: ANIME, isAdult: false, season: $season, seasonYear: $seasonYear, genre: $genre, search: $search, sort: $sort) {
%s
    }
  }
}
''' % MEDIA_FIELDS

DETAIL_QUERY = '''
query ($id: Int) {
  Media(id: $id, type: ANIME) {
%s
    characters(sort: [ROLE, RELEVANCE], perPage: 25) {
      nodes { id name { full } image { medium large } }
    }
  }
}
''' % MEDIA_FIELDS


class AniListError(Exception):
    """AniList could not be reached or did not give a usable answer."""


class AniListNotFound(AniListError):
    """AniList answered, but it has no such anime."""


_cache = {}
_paused_until = 0


def clear_cache():
    global _paused_until
    _cache.clear()
    _paused_until = 0


def browse(title=None, genre=None, year=None, season=None):
    """Find anime that match every filter given, most popular first."""
    variables = {'perPage': RESULTS_PER_PAGE, 'sort': ['POPULARITY_DESC']}
    if title:
        variables['search'] = title
        variables['sort'] = ['SEARCH_MATCH']
    if genre:
        variables['genre'] = genre
    if year:
        variables['seasonYear'] = year
    if season:
        variables['season'] = season

    key = ('browse', (title or '').lower(), genre, year, season)
    return _cached(key, lambda: [
        _to_anime(media) for media in _request(BROWSE_QUERY, variables)['Page']['media']])


def get_anime(anime_id):
    """Get one anime and its characters, as (anime, characters)."""
    def load():
        media = _request(DETAIL_QUERY, {'id': anime_id})['Media']
        if media['isAdult']:
            raise AniListNotFound('Not shown on this site')
        return _to_anime(media), _to_characters(media)

    return _cached(('anime', anime_id), load)


def _cached(key, load):
    saved = _cache.get(key)
    if saved and time.time() - saved[0] < CACHE_SECONDS:
        return saved[1]
    try:
        value = load()
    except AniListNotFound:
        raise
    except AniListError:
        # An older answer is better than no answer
        if saved:
            return saved[1]
        raise
    _cache.pop(key, None)
    while len(_cache) >= CACHE_MAX_ITEMS:
        _cache.pop(next(iter(_cache)))
    _cache[key] = (time.time(), value)
    return value


def _request(query, variables):
    global _paused_until
    if time.time() < _paused_until:
        raise AniListError('Waiting before calling AniList again')

    request = urllib.request.Request(
        API_URL,
        data=json.dumps({'query': query, 'variables': variables}).encode(),
        headers={
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': USER_AGENT,
        })
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = json.loads(response.read())
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise AniListNotFound('AniList has no such anime')
        if error.code != 400:
            _paused_until = time.time() + _pause_length(error)
        raise AniListError(f'AniList answered with status {error.code}')
    except (OSError, ValueError) as error:
        _paused_until = time.time() + PAUSE_SECONDS
        raise AniListError(f'Could not reach AniList: {error}')

    if body.get('errors') or not body.get('data'):
        raise AniListError('AniList returned an error')
    return body['data']


def _pause_length(error):
    # On a 429, AniList says how many seconds to wait
    try:
        return max(1, min(int(error.headers.get('Retry-After')), 600))
    except (TypeError, ValueError):
        return PAUSE_SECONDS


def _to_anime(media):
    """Convert AniList's format to the same format as Anime.to_dict()."""
    cover = media['coverImage'] or {}
    return {
        'id': media['id'],
        'title': media['title']['romaji'] or media['title']['native'],
        'japTitle': media['title']['native'],
        'status': media['status'],
        'desc': _clean_description(media['description']),
        'trailer': _trailer_url(media['trailer']),
        'mediumPic': cover.get('medium'),
        'largePic': cover.get('large'),
        'extraLargePic': cover.get('extraLarge'),
        'averageColor': cover.get('color'),
        'bannerPic': media['bannerImage'],
        'season': media['season'],
        'year': media['seasonYear'],
        'episodes': media['episodes'],
        'popularity': media['popularity'],
        'ranking': _all_time_rank(media['rankings']),
        'genres': ', '.join(media['genres'] or []),
    }


def _to_characters(media):
    nodes = (media['characters'] or {}).get('nodes') or []
    return [{
        'id': node['id'],
        'fullName': node['name']['full'],
        'mediumPic': node['image']['medium'],
        'largePic': node['image']['large'],
        'animeId': media['id'],
    } for node in nodes]


def _all_time_rank(rankings):
    # The show page says "Highest Rated All Time", so skip the popularity
    # rankings and the ones for a single season or year
    for ranking in rankings or []:
        if ranking['allTime'] and ranking['type'] == 'RATED':
            return ranking['rank']
    return None


def _trailer_url(trailer):
    if not trailer or not trailer['id']:
        return None
    if trailer['site'] == 'youtube':
        return f'https://www.youtube.com/watch?v={trailer["id"]}'
    if trailer['site'] == 'dailymotion':
        return f'https://www.dailymotion.com/video/{trailer["id"]}'
    return None


def _clean_description(text):
    # The show page inserts this as HTML, so only simple formatting is allowed
    if not text:
        return None
    escaped = html.escape(html.unescape(text), quote=False)
    return re.sub(r'&lt;(/?(?:br|i|b|em|strong))\s*/?&gt;', r'<\1>', escaped, flags=re.IGNORECASE)
