
from django.contrib import admin
from django.urls import path,include
from rest_framework.routers import DefaultRouter
from apps.scheduler.views import SlotViewSet

router = DefaultRouter()
router.register(r'slots', SlotViewSet, basename='slot')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/',include(router.urls)),
    path('api/',include('apps.allocation.urls')),
]
