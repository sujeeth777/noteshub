from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length, Regexp, NumberRange
from wtforms import IntegerField, RadioField
from models import User


class RegistrationForm(FlaskForm):
    """User registration form"""
    username = StringField(
        'Username',
        validators=[
            DataRequired(),
            Length(min=3, max=20),
            Regexp('^[A-Za-z0-9_]+$', message='Username must contain only letters, numbers and underscores')
        ]
    )
    email = StringField(
        'Email',
        validators=[DataRequired(), Email()]
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired(), Length(min=6, message='Password must be at least 6 characters')]
    )
    confirm_password = PasswordField(
        'Confirm Password',
        validators=[DataRequired(), EqualTo('password', message='Passwords must match')]
    )
    submit = SubmitField('Register')
    
    def validate_username(self, username):
        """Check if username already exists"""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Please choose a different one.')
    
    def validate_email(self, email):
        """Check if email already exists"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different one or login.')


class LoginForm(FlaskForm):
    """User login form"""
    username = StringField(
        'Username',
        validators=[DataRequired()]
    )
    password = PasswordField(
        'Password',
        validators=[DataRequired()]
    )
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Login')


class UploadNoteForm(FlaskForm):
    """Form for uploading notes"""
    title = StringField(
        'Note Title',
        validators=[DataRequired(), Length(min=3, max=200)]
    )
    subject = StringField(
        'Subject',
        validators=[DataRequired(), Length(min=2, max=100)]
    )
    description = TextAreaField(
        'Description',
        validators=[Length(max=500)]
    )
    file = FileField(
        'PDF File',
        validators=[
            DataRequired(),
            FileAllowed(['pdf', 'txt', 'doc', 'docx'], 'Only PDF, TXT, DOC, and DOCX files allowed')
        ]
    )
    is_public = BooleanField('Make this note public')
    submit = SubmitField('Upload Note')


class EditNoteForm(FlaskForm):
    """Form for editing notes"""
    title = StringField(
        'Note Title',
        validators=[DataRequired(), Length(min=3, max=200)]
    )
    subject = StringField(
        'Subject',
        validators=[DataRequired(), Length(min=2, max=100)]
    )
    description = TextAreaField(
        'Description',
        validators=[Length(max=500)]
    )
    is_public = BooleanField('Make this note public')
    submit = SubmitField('Update Note')


class SearchForm(FlaskForm):
    """Search form"""
    search = StringField(
        'Search',
        validators=[DataRequired(), Length(min=1, max=100)]
    )
    submit = SubmitField('Search')


class CommentForm(FlaskForm):
    """Form for adding comments"""
    content = TextAreaField(
        'Comment',
        validators=[DataRequired(), Length(min=1, max=500)]
    )
    submit = SubmitField('Post Comment')


class RatingForm(FlaskForm):
    """Form for submitting a 1-5 star rating"""
    stars = RadioField('Rating', choices=[('1','1'),('2','2'),('3','3'),('4','4'),('5','5')], validators=[DataRequired()])
    submit = SubmitField('Rate')


class UpdateProfileForm(FlaskForm):
    """Form for updating user profile"""
    username = StringField(
        'Username',
        validators=[DataRequired(), Length(min=3, max=20)]
    )
    email = StringField(
        'Email',
        validators=[DataRequired(), Email()]
    )
    bio = TextAreaField(
        'Bio',
        validators=[Length(max=500)]
    )
    submit = SubmitField('Update Profile')
    
    def __init__(self, original_username, original_email, *args, **kwargs):
        super(UpdateProfileForm, self).__init__(*args, **kwargs)
        self.original_username = original_username
        self.original_email = original_email
    
    def validate_username(self, username):
        """Check if new username is taken"""
        if username.data != self.original_username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('Username already taken.')
    
    def validate_email(self, email):
        """Check if new email is taken"""
        if email.data != self.original_email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('Email already registered.')
