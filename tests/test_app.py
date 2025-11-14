import pytest
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_index_page(client):
    """Test que la página principal carga correctamente"""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Proyecto Final B' in response.data

def test_api_endpoint(client):
    """Test del endpoint de API"""
    response = client.get('/api/data')
    assert response.status_code == 200
    assert b'success' in response.get_data(as_text=True)

def test_safe_search(client):
    """Test de búsqueda segura"""
    response = client.get('/search_safe?q=test')
    assert response.status_code == 200

def test_vulnerable_search(client):
    """Test de búsqueda vulnerable"""
    response = client.get('/search?q=test')
    assert response.status_code == 200

def test_safe_users(client):
    """Test de endpoint seguro de usuarios"""
    response = client.get('/users_safe?id=1')
    assert response.status_code == 200

def test_vulnerable_users(client):
    """Test de endpoint vulnerable de usuarios"""
    response = client.get('/users?id=1')
    assert response.status_code == 200

def test_health_check(client):
    """Test básico de salud de la aplicación"""
    response = client.get('/')
    assert response.status_code == 200