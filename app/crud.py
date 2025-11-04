from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional
from app import models, schemas

# ===== CRUD для устройств =====

def get_device(db: Session, device_id: int) -> Optional[models.Device]:
    return db.query(models.Device).filter(models.Device.id == device_id).first()

def get_device_by_name(db: Session, name: str) -> Optional[models.Device]:
    return db.query(models.Device).filter(models.Device.name == name).first()

def get_devices(db: Session, skip: int = 0, limit: int = 100) -> List[models.Device]:
    return db.query(models.Device).offset(skip).limit(limit).all()

def create_device(db: Session, device: schemas.DeviceCreate) -> models.Device:
    db_device = models.Device(
        name=device.name,
        firmware_version=device.firmware_version,
        is_active=device.is_active
    )
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device

def update_device(db: Session, device_id: int, device: schemas.DeviceUpdate) -> Optional[models.Device]:
    db_device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not db_device:
        return None
    
    update_data = device.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_device, field, value)
    
    db.commit()
    db.refresh(db_device)
    return db_device

def delete_device(db: Session, device_id: int) -> bool:
    db_device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not db_device:
        return False
    
    db.delete(db_device)
    db.commit()
    return True

# ===== CRUD для аккумуляторов =====

def get_battery(db: Session, battery_id: int) -> Optional[models.Battery]:
    return db.query(models.Battery).filter(models.Battery.id == battery_id).first()

def get_batteries(db: Session, skip: int = 0, limit: int = 100) -> List[models.Battery]:
    return db.query(models.Battery).offset(skip).limit(limit).all()

def create_battery(db: Session, battery: schemas.BatteryCreate) -> models.Battery:
    db_battery = models.Battery(
        name=battery.name,
        nominal_voltage=battery.nominal_voltage,
        residual_capacity=battery.residual_capacity,
        service_life=battery.service_life
    )
    db.add(db_battery)
    db.commit()
    db.refresh(db_battery)
    return db_battery

def update_battery(db: Session, battery_id: int, battery: schemas.BatteryUpdate) -> Optional[models.Battery]:
    db_battery = db.query(models.Battery).filter(models.Battery.id == battery_id).first()
    if not db_battery:
        return None
    
    update_data = battery.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_battery, field, value)
    
    db.commit()
    db.refresh(db_battery)
    return db_battery

def delete_battery(db: Session, battery_id: int) -> bool:
    db_battery = db.query(models.Battery).filter(models.Battery.id == battery_id).first()
    if not db_battery:
        return False
    
    db.delete(db_battery)
    db.commit()
    return True

# ===== Операции связывания =====

def add_battery_to_device(db: Session, device_id: int, battery_id: int) -> Optional[models.Device]:
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    battery = db.query(models.Battery).filter(models.Battery.id == battery_id).first()
    
    if not device or not battery:
        return None
    
    # Проверяем, не превышает ли количество подключенных АКБ 5
    if len(device.batteries) >= 5:
        raise ValueError("К устройству нельзя подключить более 5 АКБ")
    
    # Проверяем, не подключена ли уже эта АКБ
    existing_connection = db.query(models.device_battery_association).filter(
        and_(
            models.device_battery_association.c.device_id == device_id,
            models.device_battery_association.c.battery_id == battery_id
        )
    ).first()
    
    if existing_connection:
        raise ValueError("Эта АКБ уже подключена к устройству")
    
    # Добавляем связь
    device.batteries.append(battery)
    db.commit()
    db.refresh(device)
    return device

def remove_battery_from_device(db: Session, device_id: int, battery_id: int) -> Optional[models.Device]:
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    battery = db.query(models.Battery).filter(models.Battery.id == battery_id).first()
    
    if not device or not battery:
        return None
    
    # Удаляем связь
    if battery in device.batteries:
        device.batteries.remove(battery)
        db.commit()
        db.refresh(device)
    
    return device

def get_device_batteries(db: Session, device_id: int) -> List[models.Battery]:
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    return device.batteries if device else []

def get_battery_devices(db: Session, battery_id: int) -> List[models.Device]:
    battery = db.query(models.Battery).filter(models.Battery.id == battery_id).first()
    return battery.devices if battery else []

# ===== Статистика =====

def get_devices_count(db: Session) -> int:
    return db.query(models.Device).count()

def get_batteries_count(db: Session) -> int:
    return db.query(models.Battery).count()

def get_active_devices_count(db: Session) -> int:
    return db.query(models.Device).filter(models.Device.is_active == True).count()

def get_low_capacity_batteries(db: Session, threshold: float = 20.0) -> List[models.Battery]:
    return db.query(models.Battery).filter(models.Battery.residual_capacity < threshold).all()