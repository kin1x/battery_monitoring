from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Table, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

# Ассоциативная таблица для связи многие-ко-многим
device_battery_association = Table(
    'device_battery', Base.metadata,
    Column('id', Integer, primary_key=True),
    Column('device_id', Integer, ForeignKey('devices.id', ondelete='CASCADE')),
    Column('battery_id', Integer, ForeignKey('batteries.id', ondelete='CASCADE')),
    Column('connected_at', DateTime, default=func.now()),
    # Ограничение уникальности связи
    CheckConstraint('device_id IS NOT NULL AND battery_id IS NOT NULL', name='device_battery_not_null')
)

class Device(Base):
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True, nullable=False)
    firmware_version = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    
    # Связь с аккумуляторами
    batteries = relationship(
        "Battery",
        secondary=device_battery_association,
        back_populates="devices",
        lazy="selectin"  # Для загрузки связанных данных
    )
    
    def __repr__(self):
        return f"<Device(id={self.id}, name='{self.name}', firmware='{self.firmware_version}')>"

class Battery(Base):
    __tablename__ = "batteries"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), index=True, nullable=False)
    nominal_voltage = Column(Float, nullable=False)
    residual_capacity = Column(Float, nullable=False)
    service_life = Column(Integer, nullable=False)  # в днях
    created_at = Column(DateTime, default=func.now())
    
    # Связь с устройствами
    devices = relationship(
        "Device",
        secondary=device_battery_association,
        back_populates="batteries",
        lazy="selectin"
    )
    
    def __repr__(self):
        return f"<Battery(id={self.id}, name='{self.name}', voltage={self.nominal_voltage})>"