from rest_framework.routers import DefaultRouter

from .views import MarkViewSet


router = DefaultRouter()

router.register(
    "marks",
    MarkViewSet,
    basename="marks",
)

urlpatterns = router.urls
