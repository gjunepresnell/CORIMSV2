# -*- encoding: utf-8 -*-
"""
Copyright (c) 2019 - present AppSeed.us
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

try:
    from rest_framework.authtoken.views import obtain_auth_token
except:
    pass

urlpatterns = [
    path("admin/", admin.site.urls),
    # path("", include("admin_material.urls")),
    path('', include('home.urls')),
    path('', include('finance.urls')),
    path('', include('grantees.urls')),
    path('', include('application.urls')),
    path('', include('tuition.urls')),
    path('', include('detailed_reports.urls')),
    path('', include('stipend.urls')),
    path('', include('reports.urls')),
    path('', include('audit_logs.urls')),
    path('captcha/', include('captcha.urls')),  
]


# Lazy-load on routing is needed
# During the first build, API is not yet generated
try:
    urlpatterns.append(path("", include("django_dyn_api.urls")))
    urlpatterns.append(path("login/jwt/", view=obtain_auth_token))
except:
    pass

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)