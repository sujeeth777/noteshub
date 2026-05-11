"""Tests for authentication routes."""
import pytest
from models import User, db


class TestAuthentication:
    """Test user registration and login."""

    def test_register_page(self, client):
        """Test registration page loads."""
        resp = client.get('/register')
        assert resp.status_code == 200
        assert b'Register' in resp.data

    def test_register_user(self, client):
        """Test user registration."""
        resp = client.post('/register', data={
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'securepass123',
            'confirm_password': 'securepass123'
        }, follow_redirects=True)
        assert resp.status_code == 200
        user = User.query.filter_by(username='newuser').first()
        assert user is not None
        assert user.email == 'newuser@example.com'

    def test_register_duplicate_username(self, client, test_user):
        """Test registration with duplicate username."""
        resp = client.post('/register', data={
            'username': 'testuser',  # already exists
            'email': 'another@example.com',
            'password': 'pass123',
            'confirm_password': 'pass123'
        })
        assert resp.status_code == 200
        assert b'Username already exists' in resp.data

    def test_login_page(self, client):
        """Test login page loads."""
        resp = client.get('/login')
        assert resp.status_code == 200
        assert b'Login' in resp.data

    def test_login_valid(self, client, test_user):
        """Test login with valid credentials."""
        resp = client.post('/login', data={
            'username': 'testuser',
            'password': 'testpass123'
        }, follow_redirects=True)
        assert resp.status_code == 200
        # After login, should see dashboard
        assert b'Dashboard' in resp.data or b'dashboard' in resp.data

    def test_login_invalid_password(self, client, test_user):
        """Test login with invalid password."""
        resp = client.post('/login', data={
            'username': 'testuser',
            'password': 'wrongpass'
        })
        assert resp.status_code == 200
        # Should show error
        assert b'Invalid username or password' in resp.data

    def test_logout(self, client, test_user):
        """Test logout."""
        # First login
        client.post('/login', data={
            'username': 'testuser',
            'password': 'testpass123'
        })
        # Then logout
        resp = client.get('/logout', follow_redirects=True)
        assert resp.status_code == 200
