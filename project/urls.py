from rest_framework_nested import routers
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from django.conf import settings
from rest_framework.permissions import AllowAny
from rest_framework.authentication import SessionAuthentication


class SwaggerUILoginView(SpectacularSwaggerView):
    """
    Custom Swagger UI view that allows session authentication.
    This enables login from Swagger UI using Django admin credentials.
    Equivalent to USE_SESSION_AUTH=True in drf-yasg.
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [AllowAny]


class RedocUILoginView(SpectacularRedocView):
    """
    Custom ReDoc view that allows session authentication.
    """
    authentication_classes = [SessionAuthentication]
    permission_classes = [AllowAny]


urlpatterns = [
    path('admin/', admin.site.urls),
]

# Add API documentation routes if enabled
if settings.IS_SWAGGER_ENABLED:
    # Use custom views with session auth if admin login is enabled
    # This replicates USE_SESSION_AUTH from drf-yasg
    if settings.SWAGGER_ADMIN_LOGIN_ENABLED:
        swagger_view = SwaggerUILoginView.as_view(url_name='schema')
        redoc_view = RedocUILoginView.as_view(url_name='schema')
    else:
        swagger_view = SpectacularSwaggerView.as_view(url_name='schema')
        redoc_view = SpectacularRedocView.as_view(url_name='schema')
    
    urlpatterns += [
        path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
        path('swagger/', swagger_view, name='swagger-ui'),
        path('redoc/', redoc_view, name='redoc'),
    ]
    
    # Add login/logout URLs for session authentication (equivalent to LOGIN_URL/LOGOUT_URL in drf-yasg)
    if settings.SWAGGER_ADMIN_LOGIN_ENABLED:
        urlpatterns += [
            path('api-auth/login/', LoginView.as_view(template_name='admin/login.html'), name='rest_framework_login'),
            path('api-auth/logout/', LogoutView.as_view(), name='rest_framework_logout'),
        ]

apps=[
    'apps.users',
]

for app in apps:
    try:
        urlpatterns.append(path('api/', include(f'{app}.urls')))
    except ImportError as e:
        print(f"WARNING:{e}.")
        
        