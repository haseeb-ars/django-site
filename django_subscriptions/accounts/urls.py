from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/jwt/issue/', views.jwt_issue, name='jwt_issue'),
    path('accounts/jwt/refresh/', views.jwt_refresh, name='jwt_refresh'),
    path('accounts/jwt/logout/', views.jwt_logout, name='jwt_logout'),
    path('accounts/api/whoami/', views.whoami_api, name='whoami_api'),
]
