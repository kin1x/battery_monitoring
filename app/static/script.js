const API_BASE = '/api';

// Глобальные переменные для хранения данных
let devices = [];
let batteries = [];

// Инициализация приложения
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

async function initializeApp() {
    try {
        await loadInitialData();
        setupEventListeners();
        setupModal();
        updateUI();
    } catch (error) {
        console.error('Ошибка инициализации приложения:', error);
        showError('Не удалось загрузить приложение');
    }
}

// Загрузка начальных данных
async function loadInitialData() {
    try {
        await Promise.all([
            loadDevices(),
            loadBatteries(),
            loadStats()
        ]);
    } catch (error) {
        console.error('Ошибка загрузки данных:', error);
        throw error;
    }
}

// Настройка обработчиков событий
function setupEventListeners() {
    // Форма устройства
    document.getElementById('deviceForm').addEventListener('submit', handleDeviceSubmit);
    
    // Форма аккумулятора
    document.getElementById('batteryForm').addEventListener('submit', handleBatterySubmit);
    
    // Форма подключения
    document.getElementById('connectionForm').addEventListener('submit', handleConnectionSubmit);
}

// Настройка модального окна
function setupModal() {
    const modal = document.getElementById('batteriesModal');
    const closeBtn = document.querySelector('.close');
    
    closeBtn.onclick = () => modal.style.display = 'none';
    window.onclick = (event) => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    };
}

// ===== ОБРАБОТЧИКИ ФОРМ =====

async function handleDeviceSubmit(e) {
    e.preventDefault();
    await createDevice();
}

async function handleBatterySubmit(e) {
    e.preventDefault();
    await createBattery();
}

async function handleConnectionSubmit(e) {
    e.preventDefault();
    await connectBattery();
}

// ===== ФУНКЦИИ ДЛЯ УСТРОЙСТВ =====

async function loadDevices() {
    try {
        const response = await fetch(`${API_BASE}/devices/`);
        if (!response.ok) throw new Error('Ошибка загрузки устройств');
        devices = await response.json();
        renderDevicesTable();
        updateDeviceSelect();
    } catch (error) {
        console.error('Ошибка загрузки устройств:', error);
        throw error;
    }
}

async function createDevice() {
    const form = document.getElementById('deviceForm');
    const formData = {
        name: document.getElementById('deviceName').value.trim(),
        firmware_version: document.getElementById('deviceFirmware').value.trim(),
        is_active: document.getElementById('deviceActive').checked
    };

    // Валидация
    if (!formData.name || !formData.firmware_version) {
        showError('Заполните все обязательные поля');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/devices/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка создания устройства');
        }

        form.reset();
        await loadDevices();
        await loadStats();
        showSuccess('Устройство успешно создано');
    } catch (error) {
        console.error('Ошибка создания устройства:', error);
        showError(error.message);
    }
}

function renderDevicesTable() {
    const tbody = document.getElementById('devicesTableBody');
    
    if (devices.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" style="text-align: center; color: var(--text-light);">
                    Нет устройств
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = devices.map(device => `
        <tr>
            <td>${device.id}</td>
            <td>${escapeHtml(device.name)}</td>
            <td>${escapeHtml(device.firmware_version)}</td>
            <td>
                <span class="status-${device.is_active ? 'active' : 'inactive'}">
                    ${device.is_active ? 'Активно' : 'Неактивно'}
                </span>
            </td>
            <td>${device.batteries ? device.batteries.length : 0}</td>
            <td>${formatDateTime(device.created_at)}</td>
            <td class="actions">
                <button onclick="editDevice(${device.id})" class="btn-warning" title="Редактировать">
                    ✏️
                </button>
                <button onclick="deleteDevice(${device.id})" class="btn-danger" title="Удалить">
                    🗑️
                </button>
                <button onclick="viewDeviceBatteries(${device.id})" class="btn-primary" title="Просмотр АКБ">
                    🔋
                </button>
            </td>
        </tr>
    `).join('');
}

// ===== ФУНКЦИИ ДЛЯ АККУМУЛЯТОРОВ =====

async function loadBatteries() {
    try {
        const response = await fetch(`${API_BASE}/batteries/`);
        if (!response.ok) throw new Error('Ошибка загрузки АКБ');
        batteries = await response.json();
        renderBatteriesTable();
        updateBatterySelect();
    } catch (error) {
        console.error('Ошибка загрузки АКБ:', error);
        throw error;
    }
}

async function createBattery() {
    const form = document.getElementById('batteryForm');
    const formData = {
        name: document.getElementById('batteryName').value.trim(),
        nominal_voltage: parseFloat(document.getElementById('batteryVoltage').value),
        residual_capacity: parseFloat(document.getElementById('batteryCapacity').value),
        service_life: parseInt(document.getElementById('batteryLife').value)
    };

    // Валидация
    if (!formData.name || isNaN(formData.nominal_voltage) || 
        isNaN(formData.residual_capacity) || isNaN(formData.service_life)) {
        showError('Заполните все обязательные поля корректными значениями');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/batteries/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка создания АКБ');
        }

        form.reset();
        await loadBatteries();
        await loadStats();
        showSuccess('АКБ успешно создана');
    } catch (error) {
        console.error('Ошибка создания АКБ:', error);
        showError(error.message);
    }
}

function renderBatteriesTable() {
    const tbody = document.getElementById('batteriesTableBody');
    
    if (batteries.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" style="text-align: center; color: var(--text-light);">
                    Нет аккумуляторов
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = batteries.map(battery => {
        const capacityClass = battery.residual_capacity < 20 ? 'critical' : 
                            battery.residual_capacity < 50 ? 'low' : '';
        
        return `
        <tr>
            <td>${battery.id}</td>
            <td>${escapeHtml(battery.name)}</td>
            <td>${battery.nominal_voltage} В</td>
            <td>
                <div class="capacity-bar ${capacityClass}">
                    <div class="capacity-fill" style="width: ${Math.min(battery.residual_capacity, 100)}%"></div>
                    <span class="capacity-text">${battery.residual_capacity}%</span>
                </div>
            </td>
            <td>${battery.service_life} дней</td>
            <td>${formatDateTime(battery.created_at)}</td>
            <td class="actions">
                <button onclick="editBattery(${battery.id})" class="btn-warning" title="Редактировать">
                    ✏️
                </button>
                <button onclick="deleteBattery(${battery.id})" class="btn-danger" title="Удалить">
                    🗑️
                </button>
            </td>
        </tr>
    `}).join('');
}

// ===== ФУНКЦИИ ДЛЯ ПОДКЛЮЧЕНИЙ =====

function updateDeviceSelect() {
    const select = document.getElementById('connectionDevice');
    select.innerHTML = '<option value="">Выберите устройство</option>' + 
        devices.map(device => `
            <option value="${device.id}">
                ${escapeHtml(device.name)} (ID: ${device.id}, АКБ: ${device.batteries ? device.batteries.length : 0}/5)
            </option>
        `).join('');
}

function updateBatterySelect() {
    const select = document.getElementById('connectionBattery');
    select.innerHTML = '<option value="">Выберите АКБ</option>' + 
        batteries.map(battery => `
            <option value="${battery.id}">
                ${escapeHtml(battery.name)} (ID: ${battery.id}, ${battery.nominal_voltage}V)
            </option>
        `).join('');
}

async function connectBattery() {
    const deviceId = document.getElementById('connectionDevice').value;
    const batteryId = document.getElementById('connectionBattery').value;

    if (!deviceId || !batteryId) {
        showError('Выберите устройство и АКБ');
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/devices/${deviceId}/batteries/${batteryId}`, {
            method: 'POST'
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка подключения АКБ');
        }

        document.getElementById('connectionForm').reset();
        await loadDevices();
        await loadBatteries();
        showSuccess('АКБ успешно подключена к устройству');
    } catch (error) {
        console.error('Ошибка подключения АКБ:', error);
        showError(error.message);
    }
}

// ===== СТАТИСТИКА =====

async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/stats/`);
        if (!response.ok) throw new Error('Ошибка загрузки статистики');
        const stats = await response.json();
        
        document.getElementById('totalDevices').textContent = stats.total_devices;
        document.getElementById('totalBatteries').textContent = stats.total_batteries;
        document.getElementById('activeDevices').textContent = stats.active_devices;
        document.getElementById('lowCapacityBatteries').textContent = stats.low_capacity_batteries;
    } catch (error) {
        console.error('Ошибка загрузки статистики:', error);
    }
}

// ===== ФУНКЦИИ РЕДАКТИРОВАНИЯ И УДАЛЕНИЯ =====

async function editDevice(deviceId) {
    const device = devices.find(d => d.id === deviceId);
    if (!device) return;
    
    const newName = prompt('Введите новое название устройства:', device.name);
    if (newName === null) return;
    
    const newFirmware = prompt('Введите новую версию прошивки:', device.firmware_version);
    if (newFirmware === null) return;
    
    const newActive = confirm('Устройство активно?');
    
    try {
        const response = await fetch(`${API_BASE}/devices/${deviceId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                name: newName,
                firmware_version: newFirmware,
                is_active: newActive
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка обновления устройства');
        }
        
        await loadDevices();
        await loadStats();
        showSuccess('Устройство успешно обновлено');
    } catch (error) {
        console.error('Ошибка обновления устройства:', error);
        showError(error.message);
    }
}

async function editBattery(batteryId) {
    const battery = batteries.find(b => b.id === batteryId);
    if (!battery) return;
    
    const newName = prompt('Введите новое название АКБ:', battery.name);
    if (newName === null) return;
    
    const newVoltage = prompt('Введите новое напряжение:', battery.nominal_voltage);
    if (newVoltage === null) return;
    
    const newCapacity = prompt('Введите новую емкость:', battery.residual_capacity);
    if (newCapacity === null) return;
    
    const newLife = prompt('Введите новый срок службы:', battery.service_life);
    if (newLife === null) return;
    
    try {
        const response = await fetch(`${API_BASE}/batteries/${batteryId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                name: newName,
                nominal_voltage: parseFloat(newVoltage),
                residual_capacity: parseFloat(newCapacity),
                service_life: parseInt(newLife)
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка обновления АКБ');
        }
        
        await loadBatteries();
        await loadStats();
        showSuccess('АКБ успешно обновлена');
    } catch (error) {
        console.error('Ошибка обновления АКБ:', error);
        showError(error.message);
    }
}

async function deleteDevice(deviceId) {
    const device = devices.find(d => d.id === deviceId);
    if (!device) return;
    
    if (!confirm(`Вы уверены, что хотите удалить устройство "${device.name}"?`)) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/devices/${deviceId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка удаления устройства');
        }

        await loadDevices();
        await loadStats();
        showSuccess('Устройство успешно удалено');
    } catch (error) {
        console.error('Ошибка удаления устройства:', error);
        showError(error.message);
    }
}

async function deleteBattery(batteryId) {
    const battery = batteries.find(b => b.id === batteryId);
    if (!battery) return;
    
    if (!confirm(`Вы уверены, что хотите удалить АКБ "${battery.name}"?`)) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/batteries/${batteryId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка удаления АКБ');
        }

        await loadBatteries();
        await loadStats();
        showSuccess('АКБ успешно удалена');
    } catch (error) {
        console.error('Ошибка удаления АКБ:', error);
        showError(error.message);
    }
}

async function viewDeviceBatteries(deviceId) {
    try {
        const response = await fetch(`${API_BASE}/devices/${deviceId}/batteries/`);
        if (!response.ok) throw new Error('Ошибка загрузки АКБ устройства');
        const deviceBatteries = await response.json();
        
        const device = devices.find(d => d.id === deviceId);
        const modal = document.getElementById('batteriesModal');
        const modalContent = document.getElementById('modalBatteriesList');
        
        if (deviceBatteries.length === 0) {
            modalContent.innerHTML = '<p>Нет подключенных АКБ</p>';
        } else {
            modalContent.innerHTML = `
                <p><strong>Устройство:</strong> ${escapeHtml(device.name)}</p>
                <p><strong>Подключенные АКБ (${deviceBatteries.length}/5):</strong></p>
                <div class="battery-list">
                    ${deviceBatteries.map(battery => `
                        <div class="battery-item">
                            <strong>${escapeHtml(battery.name)}</strong><br>
                            Напряжение: ${battery.nominal_voltage}V<br>
                            Емкость: ${battery.residual_capacity}%<br>
                            Срок службы: ${battery.service_life} дней
                        </div>
                    `).join('')}
                </div>
            `;
        }
        
        modal.style.display = 'block';
    } catch (error) {
        console.error('Ошибка загрузки АКБ устройства:', error);
        showError('Не удалось загрузить список АКБ устройства');
    }
}

// ===== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ =====

function updateUI() {
    updateDeviceSelect();
    updateBatterySelect();
}

function escapeHtml(unsafe) {
    return unsafe
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('ru-RU');
}

function showError(message) {
    showNotification(message, 'error');
}

function showSuccess(message) {
    showNotification(message, 'success');
}

function showNotification(message, type) {
    const notifications = document.getElementById('notifications');
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    notifications.appendChild(notification);
    
    // Автоматическое удаление через 5 секунд
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 5000);
}

// Экспортируем функции для глобального использования
window.editDevice = editDevice;
window.editBattery = editBattery;
window.deleteDevice = deleteDevice;
window.deleteBattery = deleteBattery;
window.viewDeviceBatteries = viewDeviceBatteries;