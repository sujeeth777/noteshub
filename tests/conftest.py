import pytest
from app import create_app
from models import db, User, Note


@pytest.fixture
def app():
    """Create and configure app for testing."""
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Flask test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """CLI runner for testing commands."""
    return app.test_cli_runner()


@pytest.fixture
def test_user(app):
    """Create a test user."""
    user = User(username='testuser', email='test@example.com')
    user.set_password('testpass123')
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def test_note(app, test_user):
    """Create a test note."""
    note = Note(
        title='Test Note',
        subject='Math',
        description='A test note for unit tests',
        filename='test_note.pdf',
        file_size=1024,
        is_public=True,
        user_id=test_user.id
    )
    db.session.add(note)
    db.session.commit()
    return note
