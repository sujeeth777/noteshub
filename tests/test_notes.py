"""Tests for note operations."""
import pytest
from models import Note, db


class TestNotes:
    """Test note CRUD operations."""

    def test_upload_page_requires_login(self, client):
        """Test upload page requires login."""
        resp = client.get('/notes/upload')
        assert resp.status_code == 302  # redirect to login

    def test_view_note(self, client, test_note):
        """Test viewing a note."""
        resp = client.get(f'/notes/{test_note.id}')
        assert resp.status_code == 200
        assert test_note.title.encode() in resp.data
        
        # Check views incremented
        db.session.refresh(test_note)
        assert test_note.views == 1

    def test_view_private_note_unauthorized(self, client, test_note):
        """Test accessing private note without permission."""
        test_note.is_public = False
        db.session.commit()
        
        resp = client.get(f'/notes/{test_note.id}')
        # Should redirect because not logged in and not owner
        assert resp.status_code == 302

    def test_explore_page(self, client):
        """Test explore page loads."""
        resp = client.get('/explore')
        assert resp.status_code == 200
        assert b'Explore' in resp.data

    def test_search_notes(self, client, test_note):
        """Test searching for notes."""
        resp = client.get('/notes/search?q=Test')
        assert resp.status_code == 200

    def test_note_rating(self, client, test_user, test_note):
        """Test rating a note."""
        with client:
            # Login
            client.post('/login', data={
                'username': 'testuser',
                'password': 'testpass123'
            })
            # Rate the note
            resp = client.post(
                f'/notes/{test_note.id}/rate',
                data={'stars': '4'},
                follow_redirects=True
            )
            assert resp.status_code == 200
            
            # Check rating saved
            db.session.refresh(test_note)
            assert test_note.average_rating == 4.0
