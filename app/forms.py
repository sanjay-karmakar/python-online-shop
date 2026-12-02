from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, URL, EqualTo, Length
from wtforms.widgets import DateTimeLocalInput

from datetime import datetime


# Registration form
class RegistrationForm(FlaskForm):
	full_name = StringField(label="Full Name", validators=[DataRequired()])
	email = StringField(label="Email", validators=[DataRequired(), Email()])
	password = PasswordField(label="Password", validators=[DataRequired(), Length(min=8, max=32)])
	confirm_password = PasswordField(label="Confirm Password", validators=[DataRequired(), EqualTo("password"), Length(min=8, max=32)])
	submit = SubmitField(label="Create account", render_kw={"class": "btn btn-brand"})


# Login form
class LoginForm(FlaskForm):
	email = StringField(label="Email", validators=[DataRequired(), Email()])
	password = PasswordField(label="Password", validators=[DataRequired()])
	submit = SubmitField(label="Log in", render_kw={"class": "btn btn-brand"})