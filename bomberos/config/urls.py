"""
URL configuration for bomberos project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.urls import path, include

from core.api.views import *

from django.conf import settings
from django.conf.urls.static import static
from core.login.views import *
from core.user.views import *



urlpatterns = [
    path('login/', include('core.login.urls')),
    path('', include('core.login.urls')),
    path('erp/', include('core.erp.urls')),
    path('admin/', admin.site.urls),
    path('api/', include('core.api.urls')),
    path('user/', include('core.user.urls')),
    
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

path('erp/', include('core.erp.urls')),

