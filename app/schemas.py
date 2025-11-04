from pydantic import BaseModel, validator, Field
from typing import List, Optional
from datetime import datetime
from decimal import Decimal

class BatteryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Название АКБ")
    nominal_voltage: float = Field(..., gt=0, description="Номинальное напряжение (В)")
    residual_capacity: float = Field(..., ge=0, le=100, description="Остаточная емкость (%)")
    service_life: int = Field(..., gt=0, description="Срок службы (дни)")

    @validator('nominal_voltage')
    def validate_voltage(cls, v):
        if v <= 0:
            raise ValueError('Напряжение должно быть положительным числом')
        return round(v, 2)

    @validator('residual_capacity')
    def validate_capacity(cls, v):
        if v < 0 or v > 100:
            raise ValueError('Емкость должна быть в диапазоне от 0 до 100%')
        return round(v, 2)

    @validator('service_life')
    def validate_service_life(cls, v):
        if v <= 0:
            raise ValueError('Срок службы должен быть положительным числом')
        return v

class BatteryCreate(BatteryBase):
    pass

class BatteryUpdate(BatteryBase):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    nominal_voltage: Optional[float] = Field(None, gt=0)
    residual_capacity: Optional[float] = Field(None, ge=0, le=100)
    service_life: Optional[int] = Field(None, gt=0)

class Battery(BatteryBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class DeviceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Уникальное название устройства")
    firmware_version: str = Field(..., min_length=1, max_length=100, description="Версия прошивки")
    is_active: bool = Field(True, description="Состояние устройства")

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(DeviceBase):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    firmware_version: Optional[str] = Field(None, min_length=1, max_length=100)
    is_active: Optional[bool] = Field(None)

class Device(DeviceBase):
    id: int
    created_at: datetime
    batteries: List[Battery] = []
    
    class Config:
        from_attributes = True

class ConnectionCreate(BaseModel):
    device_id: int = Field(..., description="ID устройства")
    battery_id: int = Field(..., description="ID аккумулятора")

class ConnectionResponse(BaseModel):
    message: str
    device: Device

class BatteryConnection(BaseModel):
    battery_id: int
    battery_name: str
    connected_at: datetime

class DeviceWithBatteries(Device):
    connected_batteries: List[BatteryConnection] = []