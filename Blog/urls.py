"""Project URL configuration.

Django.pptx (reference slide 38): the project sends blog requests to the app,
and supplies Django's built-in account routes under /accounts/.
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),
    path('', include('blogs.urls')),
]
