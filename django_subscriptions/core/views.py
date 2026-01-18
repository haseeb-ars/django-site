from django.http import JsonResponse
from django.shortcuts import redirect


def home(request):
    return redirect('catalog:product_list')


def health_check(request):
    return JsonResponse({'status': 'ok'})
