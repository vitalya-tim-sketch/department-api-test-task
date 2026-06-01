from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from organization.views import DepartmentViewSet

router = DefaultRouter()
router.register(r'departments', DepartmentViewSet, basename='department')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
]