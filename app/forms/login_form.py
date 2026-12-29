from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms.validators import DataRequired, ValidationError
from app.models import User


def credentials_match(form, field):
    # Checking that the user exists and that the password is theirs.
    # Both failures give the same message so that login does not
    # reveal which emails have accounts.
    user = User.query.filter(User.email == form.email.data).first()
    if not user or not user.check_password(field.data):
        raise ValidationError('Invalid email or password.')


class LoginForm(FlaskForm):
    email = StringField('email', validators=[DataRequired(message='Please enter an email')])
    password = StringField('password', validators=[
                           DataRequired(message='Please enter password'), credentials_match])
