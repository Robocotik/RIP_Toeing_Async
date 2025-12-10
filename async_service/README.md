# Асинхронный сервис расчётов (Django)

Этот сервис предназначен для асинхронной обработки расчётов стоимости услуг из системы управления полётами.

## Описание работы

1. Go-бэкенд отправляет POST-запрос на `/api/calculate/` с данными об услугах заявки
2. Django-сервис принимает запрос, проверяет токен
3. Запускает асинхронный расчёт в отдельном потоке с задержкой 3 секунды
4. Для каждой услуги вычисляет: `DistanceKM * WindSpeedKMH`
5. Отправляет результаты обратно на Go-бэкенд на эндпоинт `/api/calculation-results`

## Установка и запуск

### 1. Установка зависимостей

```bash
cd async_service
pip install django djangorestframework requests
```

### 2. Запуск сервера

```bash
python manage.py runserver 8000
```

Сервис будет доступен на `http://localhost:8000`

## API Endpoints

### POST /api/calculate/

Запуск асинхронного расчёта для услуг заявки

**Request:**

```json
{
  "token": "ASYNC123",
  "fly_request_id": 1,
  "services": [
    {
      "FlyRequestID": 1,
      "RumbID": 2,
      "SegmentOrder": 1,
      "DistanceKM": 100.5,
      "WindSpeedKMH": 25.3
    }
  ]
}
```

**Response (202 Accepted):**

```json
{
  "status": "accepted",
  "message": "Calculation started for fly request 1",
  "services_count": 1
}
```

### GET /api/health/

Проверка работоспособности сервиса

**Response (200 OK):**

```json
{
  "status": "ok",
  "service": "calculation_service",
  "version": "1.0"
}
```

## Конфигурация

- **Токен аутентификации:** `ASYNC123` (хардкод в `calculator/views.py`)
- **URL Go-бэкенда:** `http://localhost:8080/api/calculation-results`
- **Порт Django:** 8000
- **Задержка расчёта:** 3 секунды

## Примечания

- Сервис не использует базу данных, все данные обрабатываются в памяти
- Расчёт выполняется асинхронно в отдельном потоке
- После завершения расчёта результаты автоматически отправляются на Go-бэкенд
