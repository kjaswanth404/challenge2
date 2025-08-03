import pytest
from app.main import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    """Test the / endpoint with a valid URL."""
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'URL Shortener API'

def test_shorten_url_success(client):
    """Test the /api/shorten endpoint with a valid URL."""
    response = client.post('/api/shorten', json={'url': 'https://www.example.com'})
    data = response.get_json()
    assert response.status_code == 201
    assert 'short_code' in data
    assert 'short_url' in data
    assert 'http://' in data['short_url'] or 'https://' in data['short_url']

def test_shorten_url_invalid(client):
    """Test the /api/shorten endpoint with an invalid URL."""
    response = client.post('/api/shorten', json={'url': 'not-a-valid-url'})
    data = response.get_json()
    assert response.status_code == 400
    assert 'error' in data
    assert 'Invalid URL' in data['error']

def test_redirect_to_url_success(client):
    """Test the redirection with a valid short code."""
    shorten_response = client.post('/api/shorten', json={'url': 'https://www.google.com'})
    short_code = shorten_response.get_json()['short_code']
    
    response = client.get(f'/{short_code}')
    assert response.status_code == 302 # Redirect status code
    assert response.headers['Location'] == 'https://www.google.com'

def test_redirect_to_url_not_found(client):
    """Test redirection with a short code that does not exist."""
    response = client.get('/nonexistentcode')
    data = response.get_json()
    assert response.status_code == 404
    assert 'error' in data
    assert 'not found' in data['error']

def test_get_stats_success(client):
    """Test the /api/stats/<short_code> endpoint for a valid code."""
    long_url = 'https://www.example.com/analytics'
    shorten_response = client.post('/api/shorten', json={'url': long_url})
    short_code = shorten_response.get_json()['short_code']
    
    client.get(f'/{short_code}')
    client.get(f'/{short_code}')
    
    stats_response = client.get(f'/api/stats/{short_code}')
    data = stats_response.get_json()
    
    assert stats_response.status_code == 200
    assert data['url'] == long_url
    assert data['clicks'] == 2
    assert 'created_at' in data

def test_get_stats_not_found(client):
    """Test the /api/stats/<short_code> endpoint for a non-existent code."""
    response = client.get('/api/stats/nonexistentcode')
    data = response.get_json()
    assert response.status_code == 404
    assert 'error' in data
    assert 'not found' in data['error']