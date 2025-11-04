import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app import crud, models, schemas

# Тестовая база данных SQLite в памяти
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    # Создаем таблицы
    Base.metadata.create_all(bind=engine)
    
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        # Очищаем таблицы после теста
        Base.metadata.drop_all(bind=engine)

def test_create_device(db_session):
    """Тест создания устройства через CRUD"""
    device_data = schemas.DeviceCreate(
        name="Test Device",
        firmware_version="v1.0.0",
        is_active=True
    )
    
    device = crud.create_device(db=db_session, device=device_data)
    
    assert device.id is not None
    assert device.name == device_data.name
    assert device.firmware_version == device_data.firmware_version
    assert device.is_active == device_data.is_active
    assert device.created_at is not None

def test_get_device(db_session):
    """Тест получения устройства через CRUD"""
    # Сначала создаем устройство
    device_data = schemas.DeviceCreate(
        name="Test Device",
        firmware_version="v1.0.0",
        is_active=True
    )
    created_device = crud.create_device(db=db_session, device=device_data)
    
    # Затем получаем его
    retrieved_device = crud.get_device(db=db_session, device_id=created_device.id)
    
    assert retrieved_device is not None
    assert retrieved_device.id == created_device.id
    assert retrieved_device.name == created_device.name

def test_get_device_not_found(db_session):
    """Тест получения несуществующего устройства"""
    device = crud.get_device(db=db_session, device_id=999)
    assert device is None

def test_get_devices(db_session):
    """Тест получения списка устройств"""
    # Создаем несколько устройств
    device1 = schemas.DeviceCreate(
        name="Device 1",
        firmware_version="v1.0.0",
        is_active=True
    )
    device2 = schemas.DeviceCreate(
        name="Device 2",
        firmware_version="v1.1.0",
        is_active=False
    )
    
    crud.create_device(db=db_session, device=device1)
    crud.create_device(db=db_session, device=device2)
    
    devices = crud.get_devices(db=db_session)
    
    assert len(devices) == 2
    assert devices[0].name == "Device 1"
    assert devices[1].name == "Device 2"

def test_update_device(db_session):
    """Тест обновления устройства"""
    # Создаем устройство
    device_data = schemas.DeviceCreate(
        name="Original Device",
        firmware_version="v1.0.0",
        is_active=True
    )
    created_device = crud.create_device(db=db_session, device=device_data)
    
    # Обновляем устройство
    update_data = schemas.DeviceUpdate(
        name="Updated Device",
        firmware_version="v2.0.0",
        is_active=False
    )
    
    updated_device = crud.update_device(
        db=db_session, 
        device_id=created_device.id, 
        device=update_data
    )
    
    assert updated_device is not None
    assert updated_device.name == "Updated Device"
    assert updated_device.firmware_version == "v2.0.0"
    assert updated_device.is_active == False

def test_delete_device(db_session):
    """Тест удаления устройства"""
    # Создаем устройство
    device_data = schemas.DeviceCreate(
        name="Device to Delete",
        firmware_version="v1.0.0",
        is_active=True
    )
    created_device = crud.create_device(db=db_session, device=device_data)
    
    # Удаляем устройство
    result = crud.delete_device(db=db_session, device_id=created_device.id)
    assert result is True
    
    # Проверяем, что устройство удалено
    deleted_device = crud.get_device(db=db_session, device_id=created_device.id)
    assert deleted_device is None

def test_create_battery(db_session):
    """Тест создания аккумулятора через CRUD"""
    battery_data = schemas.BatteryCreate(
        name="Test Battery",
        nominal_voltage=12.5,
        residual_capacity=85.0,
        service_life=365
    )
    
    battery = crud.create_battery(db=db_session, battery=battery_data)
    
    assert battery.id is not None
    assert battery.name == battery_data.name
    assert battery.nominal_voltage == battery_data.nominal_voltage
    assert battery.residual_capacity == battery_data.residual_capacity
    assert battery.service_life == battery_data.service_life
    assert battery.created_at is not None

def test_add_battery_to_device(db_session):
    """Тест подключения аккумулятора к устройству"""
    # Создаем устройство и аккумулятор
    device_data = schemas.DeviceCreate(
        name="Test Device",
        firmware_version="v1.0.0",
        is_active=True
    )
    device = crud.create_device(db=db_session, device=device_data)
    
    battery_data = schemas.BatteryCreate(
        name="Test Battery",
        nominal_voltage=12.5,
        residual_capacity=85.0,
        service_life=365
    )
    battery = crud.create_battery(db=db_session, battery=battery_data)
    
    # Подключаем аккумулятор к устройству
    updated_device = crud.add_battery_to_device(
        db=db_session,
        device_id=device.id,
        battery_id=battery.id
    )
    
    assert updated_device is not None
    assert len(updated_device.batteries) == 1
    assert updated_device.batteries[0].id == battery.id

def test_add_battery_to_device_max_limit(db_session):
    """Тест ограничения на максимальное количество АКБ на устройстве"""
    # Создаем устройство
    device_data = schemas.DeviceCreate(
        name="Test Device",
        firmware_version="v1.0.0",
        is_active=True
    )
    device = crud.create_device(db=db_session, device=device_data)
    
    # Создаем 6 аккумуляторов
    batteries = []
    for i in range(6):
        battery_data = schemas.BatteryCreate(
            name=f"Battery {i+1}",
            nominal_voltage=12.0 + i,
            residual_capacity=80.0,
            service_life=300
        )
        battery = crud.create_battery(db=db_session, battery=battery_data)
        batteries.append(battery)
    
    # Подключаем первые 5 аккумуляторов (должно быть успешно)
    for i in range(5):
        updated_device = crud.add_battery_to_device(
            db=db_session,
            device_id=device.id,
            battery_id=batteries[i].id
        )
        assert updated_device is not None
        assert len(updated_device.batteries) == i + 1
    
    # Попытка подключить шестой аккумулятор (должна быть ошибка)
    with pytest.raises(ValueError, match="нельзя подключить более 5 АКБ"):
        crud.add_battery_to_device(
            db=db_session,
            device_id=device.id,
            battery_id=batteries[5].id
        )

def test_remove_battery_from_device(db_session):
    """Тест отключения аккумулятора от устройства"""
    # Создаем устройство и аккумулятор
    device_data = schemas.DeviceCreate(
        name="Test Device",
        firmware_version="v1.0.0",
        is_active=True
    )
    device = crud.create_device(db=db_session, device=device_data)
    
    battery_data = schemas.BatteryCreate(
        name="Test Battery",
        nominal_voltage=12.5,
        residual_capacity=85.0,
        service_life=365
    )
    battery = crud.create_battery(db=db_session, battery=battery_data)
    
    # Подключаем аккумулятор
    crud.add_battery_to_device(
        db=db_session,
        device_id=device.id,
        battery_id=battery.id
    )
    
    # Отключаем аккумулятор
    updated_device = crud.remove_battery_from_device(
        db=db_session,
        device_id=device.id,
        battery_id=battery.id
    )
    
    assert updated_device is not None
    assert len(updated_device.batteries) == 0

def test_get_device_batteries(db_session):
    """Тест получения аккумуляторов устройства"""
    # Создаем устройство и аккумуляторы
    device_data = schemas.DeviceCreate(
        name="Test Device",
        firmware_version="v1.0.0",
        is_active=True
    )
    device = crud.create_device(db=db_session, device=device_data)
    
    # Создаем несколько аккумуляторов
    for i in range(3):
        battery_data = schemas.BatteryCreate(
            name=f"Battery {i+1}",
            nominal_voltage=12.0,
            residual_capacity=80.0,
            service_life=300
        )
        battery = crud.create_battery(db=db_session, battery=battery_data)
        crud.add_battery_to_device(db=db_session, device_id=device.id, battery_id=battery.id)
    
    # Получаем аккумуляторы устройства
    device_batteries = crud.get_device_batteries(db=db_session, device_id=device.id)
    
    assert len(device_batteries) == 3
    assert all(battery.name.startswith("Battery") for battery in device_batteries)

def test_get_devices_count(db_session):
    """Тест подсчета устройств"""
    # Создаем несколько устройств
    for i in range(3):
        device_data = schemas.DeviceCreate(
            name=f"Device {i+1}",
            firmware_version="v1.0.0",
            is_active=True
        )
        crud.create_device(db=db_session, device=device_data)
    
    count = crud.get_devices_count(db=db_session)
    assert count == 3

def test_get_active_devices_count(db_session):
    """Тест подсчета активных устройств"""
    # Создаем активные и неактивные устройства
    device1 = schemas.DeviceCreate(name="Active 1", firmware_version="v1.0.0", is_active=True)
    device2 = schemas.DeviceCreate(name="Active 2", firmware_version="v1.0.0", is_active=True)
    device3 = schemas.DeviceCreate(name="Inactive 1", firmware_version="v1.0.0", is_active=False)
    
    crud.create_device(db=db_session, device=device1)
    crud.create_device(db=db_session, device=device2)
    crud.create_device(db=db_session, device=device3)
    
    active_count = crud.get_active_devices_count(db=db_session)
    assert active_count == 2

def test_get_low_capacity_batteries(db_session):
    """Тест получения аккумуляторов с низкой емкостью"""
    # Создаем аккумуляторы с разной емкостью
    batteries_data = [
        ("High Cap", 12.0, 95.0, 365),   # Высокая емкость
        ("Medium Cap", 12.0, 50.0, 365), # Средняя емкость
        ("Low Cap", 12.0, 15.0, 365),    # Низкая емкость
        ("Critical Cap", 12.0, 5.0, 365) # Критическая емкость
    ]
    
    for name, voltage, capacity, life in batteries_data:
        battery_data = schemas.BatteryCreate(
            name=name,
            nominal_voltage=voltage,
            residual_capacity=capacity,
            service_life=life
        )
        crud.create_battery(db=db_session, battery=battery_data)
    
    # Получаем аккумуляторы с емкостью < 20%
    low_capacity_batteries = crud.get_low_capacity_batteries(db=db_session, threshold=20.0)
    
    assert len(low_capacity_batteries) == 2
    assert all(battery.residual_capacity < 20.0 for battery in low_capacity_batteries)