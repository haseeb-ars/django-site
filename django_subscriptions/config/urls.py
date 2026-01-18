from django.contrib import admin
from django.urls import path, include
import two_factor.urls

# two_factor.urls.urlpatterns is: ([patterns...], 'two_factor')
tf_patterns, tf_app_name = two_factor.urls.urlpatterns

urlpatterns = [
    path("admin/", admin.site.urls),

    # Django 5+ compatible: include((patterns, app_name), namespace=...)
    path("", include((tf_patterns, tf_app_name), namespace="two_factor")),

    
    
    # Your apps
    path("", include("core.urls")),
    path("", include("accounts.urls")),
    path("", include("catalog.urls")),
    path("", include("subscriptions.urls")),
    path("", include("payments.urls")),
    path("", include("dashboard.urls")),
]
