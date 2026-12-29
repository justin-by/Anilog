import io
import json
import urllib.error

import pytest

from app import anilist
from app.models import Anime, AnimeList, Character, Review, db


def make_media(**changes):
    media = {
        'id': 500,
        'title': {'romaji': 'New Show', 'native': '新番組'},
        'status': 'NOT_YET_RELEASED',
        'description': 'A <i>new</i> show.<br>Coming soon.',
        'trailer': {'id': 'abc123', 'site': 'youtube'},
        'coverImage': {'medium': 'm.jpg', 'large': 'l.jpg', 'extraLarge': 'xl.jpg', 'color': '#fff'},
        'bannerImage': 'banner.jpg',
        'season': 'WINTER',
        'seasonYear': 2027,
        'episodes': None,
        'popularity': 1000,
        'rankings': [
            {'rank': 1, 'type': 'RATED', 'allTime': False},
            {'rank': 5, 'type': 'POPULAR', 'allTime': True},
            {'rank': 42, 'type': 'RATED', 'allTime': True},
        ],
        'genres': ['Action', 'Slice of Life'],
        'isAdult': False,
        'characters': {'nodes': [
            {'id': 7, 'name': {'full': 'Hero'}, 'image': {'medium': 'hm.jpg', 'large': 'hl.jpg'}},
        ]},
    }
    media.update(changes)
    return media


class FakeAniList:
    def __init__(self):
        self.media = [make_media()]
        self.failure = None
        self.calls = []

    def urlopen(self, request, timeout):
        variables = json.loads(request.data)['variables']
        self.calls.append(variables)
        if self.failure:
            raise self.failure
        if 'id' in variables:
            matches = [media for media in self.media if media['id'] == variables['id']]
            if not matches:
                raise http_error(404)
            data = {'Media': matches[0]}
        else:
            data = {'Page': {'media': self.media}}
        return io.BytesIO(json.dumps({'data': data}).encode())


def http_error(code, headers=None):
    return urllib.error.HTTPError(anilist.API_URL, code, 'error', headers or {}, None)


@pytest.fixture
def fake(monkeypatch):
    fake = FakeAniList()
    monkeypatch.setattr(anilist.urllib.request, 'urlopen', fake.urlopen)
    return fake


@pytest.fixture
def clock(monkeypatch):
    class Clock:
        now = 1000000

    monkeypatch.setattr(anilist.time, 'time', lambda: Clock.now)
    return Clock


@pytest.fixture
def saved_show(app):
    with app.app_context():
        db.session.add_all([
            Anime(id=1, title='Old Show', japTitle='旧番組', genres='{Action,"Slice of Life"}',
                  year=2021, season='FALL', popularity=10),
            Anime(id=2, title='Another 100% Show', genres='{Drama}',
                  year=2020, season='SPRING', popularity=20),
            Character(fullName='Old Hero', animeId=1),
        ])
        db.session.commit()


def browse(client, **filters):
    response = client.patch('/api/anime', json=filters)
    assert response.status_code == 200
    return response.get_json()['animes']


def titles(client, **filters):
    return [anime['title'] for anime in browse(client, **filters)]


def log_in(client):
    response = client.post('/api/auth/login', json={
        'email': 'justin@example.com', 'password': 'correct-password'})
    assert response.status_code == 200


# Live results

def test_browse_sends_filters_and_returns_live_shows(client, fake):
    animes = browse(client, year=2027, season='WINTER', genre='Action')

    assert fake.calls == [{
        'perPage': 50, 'sort': ['POPULARITY_DESC'],
        'seasonYear': 2027, 'season': 'WINTER', 'genre': 'Action'}]
    assert animes[0]['title'] == 'New Show'
    assert animes[0]['year'] == 2027
    assert animes[0]['trailer'] == 'https://www.youtube.com/watch?v=abc123'


def test_live_show_has_same_fields_as_saved_show(app, client, fake):
    with app.app_context():
        assert set(browse(client)[0]) == set(Anime().to_dict())


def test_search_works_without_a_year(client, fake):
    browse(client, title='  new ')

    assert fake.calls == [{'perPage': 50, 'sort': ['SEARCH_MATCH'], 'search': 'new'}]


def test_show_page_and_characters_use_one_call(client, fake):
    anime = client.get('/api/anime/500').get_json()['anime']
    characters = client.get('/api/characters/anime/500').get_json()['characters']

    assert anime['title'] == 'New Show'
    assert characters == [{
        'id': 7, 'fullName': 'Hero', 'mediumPic': 'hm.jpg', 'largePic': 'hl.jpg', 'animeId': 500}]
    assert len(fake.calls) == 1


def test_ranking_is_the_all_time_rating(client, fake):
    assert browse(client)[0]['ranking'] == 42

    anilist.clear_cache()
    fake.media = [make_media(rankings=[{'rank': 1, 'type': 'RATED', 'allTime': False}])]
    assert browse(client)[0]['ranking'] is None


def test_show_with_missing_info(client, fake):
    fake.media = [make_media(
        description=None, trailer=None, bannerImage=None, season=None, seasonYear=None,
        rankings=[], genres=[], characters={'nodes': []})]

    response = client.get('/api/anime/500')

    assert response.status_code == 200
    assert response.get_json()['anime']['trailer'] is None


def test_description_only_keeps_simple_formatting():
    clean = anilist._clean_description

    assert clean('A <i>new</i> show.<br><BR />Tom &amp; Jerry') == 'A <i>new</i> show.<br><BR>Tom &amp; Jerry'
    assert clean('<script>alert(1)</script>') == '&lt;script&gt;alert(1)&lt;/script&gt;'
    assert clean('&lt;img src=x onerror=alert(1)&gt;') == '&lt;img src=x onerror=alert(1)&gt;'
    assert clean('<i onclick="x()">hi</i>') == '&lt;i onclick="x()"&gt;hi</i>'


def test_adult_and_unknown_shows_are_not_found(client, fake):
    fake.media = [make_media(isAdult=True)]

    assert client.get('/api/anime/500').status_code == 404
    assert client.get('/api/anime/999').status_code == 404
    assert client.get('/api/anime/99999999999').status_code == 404


@pytest.mark.parametrize('filters', [
    {'year': '2027'}, {'year': True}, {'year': 5}, {'season': 'AUTUMN'},
    {'title': 5}, {'genre': ['Action']}, {'season': ['FALL']}])
def test_bad_filters_never_reach_anilist(client, fake, filters):
    assert client.patch('/api/anime', json=filters).status_code == 400
    assert fake.calls == []


# Cache and rate limit

def test_same_search_is_cached_for_three_hours(client, fake, clock):
    browse(client, title='New')
    browse(client, title='new')
    assert len(fake.calls) == 1

    clock.now += anilist.CACHE_SECONDS + 1
    browse(client, title='new')
    assert len(fake.calls) == 2


def test_cache_does_not_grow_forever(client, fake, monkeypatch):
    monkeypatch.setattr(anilist, 'CACHE_MAX_ITEMS', 3)
    for year in range(2000, 2010):
        browse(client, year=year)

    assert len(anilist._cache) == 3


def test_expired_result_is_used_if_anilist_goes_down(client, fake, clock):
    browse(client, year=2027)
    clock.now += anilist.CACHE_SECONDS + 1
    fake.failure = OSError('down')

    assert titles(client, year=2027) == ['New Show']


def test_waits_as_long_as_anilist_asks(client, fake, clock):
    fake.failure = http_error(429, {'Retry-After': '30'})
    browse(client, year=2027)
    fake.failure = None

    clock.now += 29
    assert browse(client, year=2027) == []
    assert len(fake.calls) == 1

    clock.now += 2
    assert titles(client, year=2027) == ['New Show']


# Fallback to saved shows

@pytest.mark.parametrize('failure', [
    OSError('down'), TimeoutError(), http_error(500), http_error(403), http_error(429)],
    ids=['offline', 'timeout', '500', '403', '429'])
def test_saved_shows_are_used_when_anilist_is_down(client, fake, saved_show, failure):
    fake.failure = failure

    assert titles(client) == ['Another 100% Show', 'Old Show']
    assert client.get('/api/anime/1').get_json()['anime']['title'] == 'Old Show'
    characters = client.get('/api/characters/anime/1').get_json()['characters']
    assert [character['fullName'] for character in characters] == ['Old Hero']


def test_saved_shows_can_be_filtered(client, saved_show):
    assert titles(client, title='OLD') == ['Old Show']
    assert titles(client, title='show') == ['Another 100% Show', 'Old Show']
    assert titles(client, title='100%') == ['Another 100% Show']
    assert titles(client, title='_') == []
    assert titles(client, genre='Slice of Life') == ['Old Show']
    assert titles(client, year=2020) == ['Another 100% Show']
    assert titles(client, year=2020, season='FALL') == []


def test_unsaved_show_gives_a_clear_error_when_anilist_is_down(client):
    response = client.get('/api/anime/500')

    assert response.status_code == 503
    assert 'not available right now' in response.get_json()['errors'][0]


# Saving shows

def test_adding_to_watchlist_saves_the_show(app, client, fake):
    log_in(client)

    response = client.post('/api/animelist/500', json={'status': 'PLANNING', 'rating': 0})

    assert response.status_code == 200
    assert response.get_json()['anime']['anime']['title'] == 'New Show'
    with app.app_context():
        assert Anime.query.get(500).year == 2027
        assert AnimeList.query.count() == 1


def test_reviewing_saves_the_show_once(app, client, fake):
    log_in(client)

    for content in ('Good', 'Still good'):
        response = client.post('/api/reviews/anime/500', json={'content': content, 'rating': 8})
        assert response.status_code == 200

    with app.app_context():
        assert Anime.query.filter_by(id=500).count() == 1
        assert Review.query.count() == 2


def test_browsing_does_not_save_shows(app, client, fake):
    browse(client, year=2027)
    client.get('/api/anime/500')

    with app.app_context():
        assert Anime.query.count() == 0


def test_cannot_add_a_show_that_does_not_exist(app, client, fake):
    log_in(client)

    response = client.post('/api/animelist/999', json={'status': 'PLANNING', 'rating': 0})

    assert response.status_code == 404
    assert response.get_json()['errors'] == ['Anime not found.']
    with app.app_context():
        assert AnimeList.query.count() == 0


def test_logged_out_visitor_cannot_save_shows(app, client, fake):
    client.post('/api/animelist/500', json={'status': 'PLANNING', 'rating': 0})

    with app.app_context():
        assert Anime.query.count() == 0
