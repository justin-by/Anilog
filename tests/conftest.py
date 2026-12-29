import os

# These must be set before the app is imported, because app/config.py reads
# them at import time. The tests never touch the real database.
os.environ['DATABASE_URL'] = 'sqlite://'
os.environ['SECRET_KEY'] = 'test-secret-key'
os.environ['FLASK_ENV'] = 'testing'

import pytest

from app import anilist
from app import app as flask_app
from app.models import User, db


@pytest.fixture(autouse=True)
def no_real_anilist_calls(monkeypatch):
    # Tests act as if AniList is down unless they set up their own fake answer
    def refuse(request, timeout):
        raise OSError('Tests must not call AniList')

    anilist.clear_cache()
    monkeypatch.setattr(anilist.urllib.request, 'urlopen', refuse)
    yield
    anilist.clear_cache()


@pytest.fixture
def app():
    flask_app.config['TESTING'] = True
    flask_app.config['SQLALCHEMY_ECHO'] = False
    with flask_app.app_context():
        db.create_all()
        db.session.add(User(
            username='justin', email='justin@example.com', password='correct-password'))
        db.session.commit()
    yield flask_app
    with flask_app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    client = app.test_client()
    # The first request sets the csrf_token cookie that the forms check
    client.get('/api/auth/')
    return client
