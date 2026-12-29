from app.models import User

LOGIN_ERROR = ['Invalid email or password.']


def log_in(client, email, password):
    return client.post('/api/auth/login', json={'email': email, 'password': password})


def sign_up(client, password, repeat_password):
    return client.post('/api/auth/signup', json={
        'username': 'newuser',
        'email': 'new@example.com',
        'password': password,
        'repeatPassword': repeat_password,
    })


def is_logged_in(client):
    return 'errors' not in client.get('/api/auth/').get_json()


def test_login_with_correct_password(client):
    response = log_in(client, 'justin@example.com', 'correct-password')

    assert response.status_code == 200
    assert response.get_json()['email'] == 'justin@example.com'
    assert is_logged_in(client)


def test_login_with_wrong_password_is_rejected(client):
    response = log_in(client, 'justin@example.com', 'wrong-password')

    assert response.status_code == 401
    assert response.get_json()['errors'] == LOGIN_ERROR
    assert not is_logged_in(client)


def test_login_with_unknown_email_is_rejected(client):
    response = log_in(client, 'nobody@example.com', 'correct-password')

    assert response.status_code == 401
    # Same message as a wrong password, so login does not reveal which emails exist
    assert response.get_json()['errors'] == LOGIN_ERROR
    assert not is_logged_in(client)


def test_login_with_blank_password_is_rejected(client):
    response = log_in(client, 'justin@example.com', '')

    assert response.status_code == 401
    assert response.get_json()['errors'] == ['Please enter password']
    assert not is_logged_in(client)


def test_signup_with_matching_passwords(client):
    response = sign_up(client, 'new-password', 'new-password')

    assert response.status_code == 200
    assert is_logged_in(client)

    # The new account works with its own password
    client.get('/api/auth/logout')
    assert not is_logged_in(client)
    assert log_in(client, 'new@example.com', 'new-password').status_code == 200


def test_signup_with_different_passwords_is_rejected(app, client):
    response = sign_up(client, 'new-password', 'typo-password')

    assert response.status_code == 401
    assert response.get_json()['errors'] == ['Passwords do not match.']
    assert not is_logged_in(client)
    with app.app_context():
        assert User.query.filter_by(email='new@example.com').first() is None
