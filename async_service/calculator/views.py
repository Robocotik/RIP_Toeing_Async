import time
import threading
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json

# Захардкоженный токен для аутентификации
AUTH_TOKEN = "ASYNC123"

# URL Go-бэкенда для отправки результатов
GO_BACKEND_URL = "http://localhost:8080/api/calculation-results"


def calculate_service_cost(service):
    """
    Расчёт стоимости услуги: DistanceKM * WindSpeedKMH
    """
    distance = service.get('DistanceKM', 0)
    wind_speed = service.get('WindSpeedKMH', 0)
    return distance * wind_speed


def process_calculation_async(fly_request_id, services, token):
    """
    Асинхронная функция для обработки расчёта с задержкой
    """
    # Имитация задержки обработки (3 секунды)
    time.sleep(3)
    
    # Выполняем расчёт для каждой услуги
    results = []
    for service in services:
        result = calculate_service_cost(service)
        results.append({
            'FlyRequestID': service.get('FlyRequestID'),
            'RumbID': service.get('RumbID'),
            'SegmentOrder': service.get('SegmentOrder'),
            'CalculationResult': round(result, 2)
        })
    
    # Отправляем результаты обратно на Go-бэкенд
    try:
        response = requests.post(
            GO_BACKEND_URL,
            json={
                'token': token,
                'fly_request_id': fly_request_id,
                'results': results
            },
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        print(f"Results sent to Go backend. Status: {response.status_code}")
    except Exception as e:
        print(f"Error sending results to Go backend: {e}")


@csrf_exempt
@require_http_methods(["POST"])
def calculate_services(request):
    """
    Endpoint для приёма данных от Go-бэкенда и запуска асинхронного расчёта
    
    Ожидаемый формат данных:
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
            },
            ...
        ]
    }
    """
    try:
        data = json.loads(request.body)
        
        # Проверяем токен
        token = data.get('token', '')
        if token != AUTH_TOKEN:
            return JsonResponse({
                'status': 'error',
                'message': 'Invalid authentication token'
            }, status=401)
        
        fly_request_id = data.get('fly_request_id')
        services = data.get('services', [])
        
        if not fly_request_id or not services:
            return JsonResponse({
                'status': 'error',
                'message': 'Missing fly_request_id or services'
            }, status=400)
        
        # Запускаем асинхронную обработку в отдельном потоке
        thread = threading.Thread(
            target=process_calculation_async,
            args=(fly_request_id, services, token)
        )
        thread.daemon = True
        thread.start()
        
        return JsonResponse({
            'status': 'accepted',
            'message': f'Calculation started for fly request {fly_request_id}',
            'services_count': len(services)
        }, status=202)
        
    except json.JSONDecodeError:
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)


@require_http_methods(["GET"])
def health_check(request):
    """
    Endpoint для проверки работоспособности сервиса
    """
    return JsonResponse({
        'status': 'ok',
        'service': 'calculation_service',
        'version': '1.0'
    })
