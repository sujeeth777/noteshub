from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    """User model for authentication"""
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    bio = db.Column(db.String(500), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    notes = db.relationship('Note', backref='author', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class Note(db.Model):
    """Note model for uploaded documents"""
    __tablename__ = 'note'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False, index=True)
    subject = db.Column(db.String(100), nullable=False, index=True)
    description = db.Column(db.Text, default='')
    filename = db.Column(db.String(255), nullable=False, unique=True)
    file_size = db.Column(db.Integer, default=0)  # in bytes
    downloads = db.Column(db.Integer, default=0, index=True)
    views = db.Column(db.Integer, default=0, index=True)
    # Ratings relationship - stored in separate table to allow per-user ratings
    
    is_public = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Relationships
    tags = db.relationship('Tag', secondary='note_tag', backref='notes', lazy='select')
    comments = db.relationship('Comment', backref='note', lazy='dynamic', cascade='all, delete-orphan')
    ratings = db.relationship('Rating', backref='note', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Note {self.title}>'

    @property
    def average_rating(self):
        """Compute average rating (0-5) for the note."""
        total = 0
        count = self.ratings.count()
        if count == 0:
            return 0.0
        for r in self.ratings:
            total += r.stars
        return round(total / count, 2)


class Tag(db.Model):
    """Tag model for categorizing notes"""
    __tablename__ = 'tag'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Tag {self.name}>'


class NoteTag(db.Model):
    """Association table for Note and Tag"""
    __tablename__ = 'note_tag'
    
    note_id = db.Column(db.Integer, db.ForeignKey('note.id', ondelete='CASCADE'), primary_key=True)
    tag_id = db.Column(db.Integer, db.ForeignKey('tag.id', ondelete='CASCADE'), primary_key=True)


class Comment(db.Model):
    """Comment model for note discussions"""
    __tablename__ = 'comment'
    
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    note_id = db.Column(db.Integer, db.ForeignKey('note.id', ondelete='CASCADE'), nullable=False)
    
    # Relationships
    author = db.relationship('User', backref='comments')
    
    def __repr__(self):
        return f'<Comment by {self.author.username}>'


class Rating(db.Model):
    """Per-user rating for a note (1-5 stars)"""
    __tablename__ = 'rating'

    id = db.Column(db.Integer, primary_key=True)
    stars = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    note_id = db.Column(db.Integer, db.ForeignKey('note.id', ondelete='CASCADE'), nullable=False)

    # Relationships
    user = db.relationship('User', backref='ratings')

    def __repr__(self):
        return f'<Rating {self.stars} by {self.user.username} for note {self.note_id}>'
