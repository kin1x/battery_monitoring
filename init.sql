-- Инициализация базы данных battery-monitoring
-- Создание тестовых данных для системы мониторинга АКБ

-- Вставка тестовых устройств
INSERT INTO devices (name, firmware_version, is_active, created_at) VALUES
('Главный контроллер', 'v2.1.0', true, NOW() - INTERVAL '30 days'),
('Температурный монитор', 'v1.5.3', true, NOW() - INTERVAL '25 days'),
('Резервный модуль', 'v0.9.1', false, NOW() - INTERVAL '15 days'),
('Мобильный датчик', 'v1.2.4', true, NOW() - INTERVAL '10 days'),
('Стационарный измеритель', 'v3.0.0', true, NOW() - INTERVAL '5 days'),
('Тестовый стенд', 'v0.8.2', true, NOW() - INTERVAL '2 days')
ON CONFLICT (name) DO NOTHING;

-- Вставка тестовых аккумуляторов
INSERT INTO batteries (name, nominal_voltage, residual_capacity, service_life, created_at) VALUES
('АКБ-001', 12.0, 95.5, 720, NOW() - INTERVAL '100 days'),
('АКБ-002', 24.0, 87.2, 540, NOW() - INTERVAL '80 days'),
('АКБ-003', 12.0, 45.8, 120, NOW() - INTERVAL '50 days'),
('АКБ-004', 48.0, 92.1, 365, NOW() - INTERVAL '30 days'),
('АКБ-005', 12.0, 78.3, 240, NOW() - INTERVAL '20 days'),
('АКБ-006', 24.0, 15.2, 30, NOW() - INTERVAL '10 days'),
('АКБ-007', 12.0, 98.5, 600, NOW() - INTERVAL '5 days'),
('АКБ-008', 36.0, 32.7, 90, NOW() - INTERVAL '3 days'),
('АКБ-009', 12.0, 88.9, 400, NOW() - INTERVAL '1 days'),
('АКБ-010', 24.0, 5.8, 15, NOW())
ON CONFLICT DO NOTHING;

-- Создание связей между устройствами и аккумуляторами
INSERT INTO device_battery (device_id, battery_id, connected_at) VALUES
(1, 1, NOW() - INTERVAL '30 days'),
(1, 2, NOW() - INTERVAL '25 days'),
(1, 3, NOW() - INTERVAL '20 days'),
(2, 4, NOW() - INTERVAL '15 days'),
(2, 5, NOW() - INTERVAL '10 days'),
(3, 6, NOW() - INTERVAL '5 days'),
(4, 7, NOW() - INTERVAL '3 days'),
(4, 8, NOW() - INTERVAL '2 days'),
(5, 9, NOW() - INTERVAL '1 days'),
(6, 10, NOW())
ON CONFLICT DO NOTHING;

-- Обновление статистики
ANALYZE;