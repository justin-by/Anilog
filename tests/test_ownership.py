import pytest

from app.models import Anime, Review, User, db


@pytest.fixture
def data(app):
    """A second user, plus one review written by justin."""
    with app.app_context():
        other = User(username='other', email='other@example.com', password='other-password')
        anime = Anime(**{
            column.name: 1 if column.type.python_type is int else 'test'
            for column in Anime.__table__.columns if column.name != 'id'
        })
        db.session.add_all([other, anime])
        db.session.commit()
        justin = User.query.filter_by(username='justin').first()
        review = Review(userId=justin.id, animeId=anime.id, content='Great show', rating=9)
        db.session.add(review)
        db.session.commit()
        return {
            'justin': justin.id,
            'other': other.id,
            'review_url': f'/api/reviews/{review.id}/anime/{anime.id}',
            'review': review.id,
        }


def log_in(client, email, password):
    response = client.post('/api/auth/login', json={'email': email, 'password': password})
    assert response.status_code == 200


def log_in_as_justin(client):
    log_in(client, 'justin@example.com', 'correct-password')


def log_in_as_other(client):
    log_in(client, 'other@example.com', 'other-password')


def update_profile(client, user_id, **changes):
    body = {
        'username': 'justin',
        'email': 'justin@example.com',
        'password': 'new-password',
        'repeatPassword': 'new-password',
    }
    body.update(changes)
    return client.patch(f'/api/users/{user_id}', json=body)


def get_user(app, user_id):
    with app.app_context():
        user = User.query.get(user_id)
        return user.username, user.email, user.hashed_password


def get_review(app, review_id):
    with app.app_context():
        review = Review.query.get(review_id)
        return review and (review.content, review.rating)


# Profile

def test_user_can_update_own_profile(app, client, data):
    log_in_as_justin(client)

    response = update_profile(client, data['justin'], username='justin2')

    assert response.status_code == 200
    assert get_user(app, data['justin'])[0] == 'justin2'


def test_user_can_change_password_and_keep_username_and_email(client, data):
    log_in_as_justin(client)

    assert update_profile(client, data['justin']).status_code == 200

    client.get('/api/auth/logout')
    log_in(client, 'justin@example.com', 'new-password')


def test_user_cannot_update_someone_elses_profile(app, client, data):
    before = get_user(app, data['justin'])
    log_in_as_other(client)

    response = update_profile(client, data['justin'], username='stolen', email='stolen@example.com')

    assert response.status_code == 403
    assert get_user(app, data['justin']) == before


def test_profile_rejects_different_passwords(app, client, data):
    before = get_user(app, data['justin'])
    log_in_as_justin(client)

    response = update_profile(client, data['justin'], repeatPassword='typo-password')

    assert response.status_code == 401
    assert response.get_json()['errors'] == ['Passwords do not match.']
    assert get_user(app, data['justin']) == before


def test_profile_rejects_username_and_email_already_in_use(app, client, data):
    before = get_user(app, data['justin'])
    log_in_as_justin(client)

    response = update_profile(client, data['justin'], username='other', email='other@example.com')

    assert response.status_code == 401
    assert response.get_json()['errors'] == [
        'Username is already in use.', 'Email address is already in use.']
    assert get_user(app, data['justin']) == before


# Reviews

def test_user_can_edit_and_delete_own_review(app, client, data):
    log_in_as_justin(client)

    response = client.patch(data['review_url'], json={'content': 'Even better', 'rating': 10})
    assert response.status_code == 200
    assert get_review(app, data['review']) == ('Even better', 10)

    assert client.delete(data['review_url']).status_code == 200
    assert get_review(app, data['review']) is None


def test_user_cannot_edit_or_delete_someone_elses_review(app, client, data):
    log_in_as_other(client)

    response = client.patch(data['review_url'], json={'content': 'Bad show', 'rating': 1})
    assert response.status_code == 403
    assert client.delete(data['review_url']).status_code == 403
    assert get_review(app, data['review']) == ('Great show', 9)


def test_logged_out_visitor_cannot_edit_or_delete_review(app, client, data):
    client.patch(data['review_url'], json={'content': 'Bad show', 'rating': 1})
    client.delete(data['review_url'])

    assert get_review(app, data['review']) == ('Great show', 9)


def test_missing_review_returns_404(client, data):
    log_in_as_justin(client)

    assert client.delete('/api/reviews/999/anime/1').status_code == 404
