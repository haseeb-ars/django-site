from django.shortcuts import get_object_or_404, render

from dashboard.services import track_event
from .models import Product


def product_list(request):
    products = Product.objects.filter(active=True)
    track_event(request, event_type='view', product=None)
    return render(request, 'catalog/product_list.html', {'products': products})


def product_detail(request, slug: str):
    product = get_object_or_404(Product, slug=slug, active=True)
    track_event(request, event_type='view', product=product)
    return render(request, 'catalog/product_detail.html', {'product': product})
