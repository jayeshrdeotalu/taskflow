from django.urls import path
from rest_framework.routers import DefaultRouter
from apps.jobs.views import JobViewSet

router = DefaultRouter()
router.register(r'jobs', JobViewSet, basename='job')

app_name = 'jobs'

urlpatterns = router.urls
