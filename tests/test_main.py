import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import get_db, Base
from app import models

# Тестовая база данных SQLite в памяти
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(scope="function")
def test_db():
    # Создаем таблицы
    Base.metadata.create_all(bind=engine)
    yield
    # Очищаем таблицы после теста
    Base.metadata.drop_all(bind=engine)

def test_health_check():
    """Тест проверки здоровья приложения"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "service" in data

def test_read_root():
    """Тест корневого endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

def test_create_device_success(test_db):
    """Тест успешного создания устройства"""
    device_data = {
        "name": "Test Device 1",
        "firmware_version": "v1.0.0",
        "is_active": True
    }
    response = client.post("/api/devices/", json=device_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == device_data["name"]
    assert data["firmware_version"] == device_data["firmware_version"]
    assert data["is_active"] == device_data["is_active"]
    assert "id" in data
    assert "created_at" in data

def test_create_device_duplicate_name(test_db):
    """Тест создания устройства с дублирующимся именем"""
    device_data = {
        "name": "Unique Device",
        "firmware_version": "v1.0.0",
        "is_active": True
    }
    
    # Первое создание - должно быть успешно
    response1 = client.post("/api/devices/", json=device_data)
    assert response1.status_code == 201
    
    # Второе создание с тем же именем - должно быть ошибка
    response2 = client.post("/api/devices/", json=device_data)
    assert response2.status_code == 400
    assert "уже существует" in response2.json()["detail"]

def test_create_battery_success(test_db):
    """Тест успешного создания аккумулятора"""
    battery_data = {
        "name": "Test Battery 1",
        "nominal_voltage": 12.5,
        "residual_capacity": 85.0,
        "service_life": 365
    }
    response = client.post("/api/batteries/", json=battery_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == battery_data["name"]
    assert data["nominal_voltage"] == battery_data["nominal_voltage"]
    assert data["residual_capacity"] == battery_data["residual_capacity"]
    assert data["service_life"] == battery_data["service_life"]
    assert "id" in data
    assert "created_at" in data

def test_create_battery_invalid_data(test_db):
    """Тест создания аккумулятора с невалидными данными"""
    battery_data = {
        "name": "Test Battery",
        "nominal_voltage": -5.0,  # Отрицательное напряжение
        "residual_capacity": 150.0,  # Емкость > 100%
        "service_life": -10  # Отрицательный срок службы
    }
    response = client.post("/api/batteries/", json=battery_data)
    # FastAPI автоматически валидирует данные
    assert response.status_code == 422  # Unprocessable Entity

def test_get_devices_empty(test_db):
    """Тест получения пустого списка устройств"""
    response = client.get("/api/devices/")
    assert response.status_code == 200
    assert response.json() == []

def test_get_batteries_empty(test_db):
    """Тест получения пустого списка аккумуляторов"""
    response = client.get("/api/batteries/")
    assert response.status_code == 200
    assert response.json() == []

def test_get_nonexistent_device(test_db):
    """Тест получения несуществующего устройства"""
    response = client.get("/api/devices/999")
    assert response.status_code == 404
    assert "не найдено" in response.json()["detail"]

def test_get_nonexistent_battery(test_db):
    """Тест получения несуществующего аккумулятора"""
    response = client.get("/api/batteries/999")
    assert response.status_code == 404
    assert "не найдена" in response.json()["detail"]

def test_device_crud_operations(test_db):
    """Полный тест CRUD операций для устройства"""
    # Create
    device_data = {
        "name": "CRUD Test Device",
        "firmware_version": "v1.0.0",
        "is_active": True
    }
    create_response = client.post("/api/devices/", json=device_data)
    assert create_response.status_code == 201
    device_id = create_response.json()["id"]
    
    # Read
    get_response = client.get(f"/api/devices/{device_id}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == device_data["name"]
    
    # Update
    update_data = {
        "name": "Updated Device",
        "firmware_version": "v2.0.0",
        "is_active": False
    }
    update_response = client.put(f"/api/devices/{device_id}", json=update_data)
    assert update_response.status_code == 200
    assert update_response.json()["name"] == update_data["name"]
    assert update_response.json()["is_active"] == update_data["is_active"]
    
    # Delete
    delete_response = client.delete(f"/api/devices/{device_id}")
    assert delete_response.status_code == 200
    
    # Verify deletion
    get_after_delete = client.get(f"/api/devices/{device_id}")
    assert get_after_delete.status_code == 404

def test_battery_crud_operations(test_db):
    """Полный тест CRUD операций для аккумулятора"""
    # Create
    battery_data = {
        "name": "CRUD Test Battery",
        "nominal_voltage": 24.0,
        "residual_capacity": 90.0,
        "service_life": 500
    }
    create_response = client.post("/api/batteries/", json=battery_data)
    assert create_response.status_code == 201
    battery_id = create_response.json()["id"]
    
    # Read
    get_response = client.get(f"/api/batteries/{battery_id}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == battery_data["name"]
    
    # Update
    update_data = {
        "name": "Updated Battery",
        "nominal_voltage": 36.0,
        "residual_capacity": 80.0,
        "service_life": 400
    }
    update_response = client.put(f"/api/batteries/{battery_id}", json=update_data)
    assert update_response.status_code == 200
    assert update_response.json()["nominal_voltage"] == update_data["nominal_voltage"]
    
    # Delete
    delete_response = client.delete(f"/api/batteries/{battery_id}")
    assert delete_response.status_code == 200
    
    # Verify deletion
    get_after_delete = client.get(f"/api/batteries/{battery_id}")
    assert get_after_delete.status_code == 404

def test_stats_endpoint(test_db):
    """Тест endpoint статистики"""
    response = client.get("/api/stats/")
    assert response.status_code == 200
    data = response.json()
    assert "total_devices" in data
    assert "total_batteries" in data
    assert "active_devices" in data
    assert "low_capacity_batteries" in data
    assert "inactive_devices" in data