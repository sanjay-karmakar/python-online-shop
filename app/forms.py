from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SubmitField, validators, SelectField, BooleanField
from wtforms.fields import choices
from wtforms.fields.choices import SelectChoice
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


# Address form
class AddressForm(FlaskForm):
	first_name = StringField(label="First Name", validators=[DataRequired()])
	last_name = StringField(label="Last Name", validators=[DataRequired()])
	email = StringField(label="Email", validators=[DataRequired(), Email()])
	phone = StringField(label="Phone Number", validators=[DataRequired(), Length(min=8, max=32)])
	address_line1 = StringField(label="Address Line 1", validators=[DataRequired()])
	address_line2 = StringField(label="Apartment, suite, landmark (optional)")
	city = StringField(label="City", validators=[DataRequired()])
	state = StringField(label="State", validators=[DataRequired()])
	zip_code = StringField(label="ZIP / PIN", validators=[DataRequired()])
	country = SelectField(label="Country", choices=[("India", "India"), ("United States", "United States"), ("United Kingdom", "United Kingdom"), ("Canada", "Canada"), ("Australia", "Australia")], default="India", validators=[DataRequired()])
	order_notes = TextAreaField(label="Order Notes (optional)", render_kw={"placeholder": "Delivery instructions, gift message, etc.", "rows": 3})
	submit = SubmitField(label="Place order", render_kw={"class": "btn btn-brand w-100 mt-3"})
