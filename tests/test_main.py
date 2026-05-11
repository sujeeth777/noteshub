"""Tests for main routes."""
import pytest


class TestMain:
    """Test main application routes."""

    def test_home_page(self, client):
        """Test home page loads."""
        resp = client.get('/')
        assert resp.status_code == 200
        assert b'NotesHub' in resp.data or b'notes' in resp.data.lower()

    def test_explore_public(self, client):
        """Test explore page is public."""
        resp = client.get('/explore')
        assert resp.status_code == 200

    def test_dashboard_requires_login(self, client):
        """Test dashboard requires login."""
        resp = client.get('/dashboard')
        assert resp.status_code == 302  # redirect

    def test_dashboard_authenticated(self, client):
        """Test dashboard for logged-in user."""
        with client:
            resp = client.post('/login', data={
                'username': 'testuser',
                'password': 'testpass123'
            }, follow_redirects=True)
            assert resp.status_code == 200
            # Verify we're on dashboard after login
            assert b'Dashboard' in resp.data or b'dashboard' in resp.data

    def test_profile_page(self, client, test_user):
        """Test user profile page."""
        resp = client.get(f'/profile/{test_user.username}')
        assert resp.status_code == 200
        assert test_user.username.encode() in resp.data
