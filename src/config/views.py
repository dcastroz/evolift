from django.http import JsonResponse
from django.views.csrf import csrf_failure as pagina_csrf


def csrf_failure(request, reason=''):
    if request.path.startswith('/api/v1/'):
        return JsonResponse({'error': {'code': 'csrf_failed', 'message': 'Token CSRF inválido ou ausente.', 'details': {}}}, status=403)
    return pagina_csrf(request, reason=reason)


def health(request):
    return JsonResponse({'status': 'ok'})
