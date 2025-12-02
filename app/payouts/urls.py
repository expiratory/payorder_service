from rest_framework.routers import DefaultRouter

from payouts.viewsets import PayoutViewSet

router = DefaultRouter()
router.register(r"", PayoutViewSet)

urlpatterns = router.urls
