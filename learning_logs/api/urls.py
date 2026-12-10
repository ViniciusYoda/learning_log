from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token

from .views import EntryViewSet, RevokeTokenView, TopicViewSet

app_name = "api"

router = DefaultRouter()
router.register("topics", TopicViewSet, basename="topic")
router.register("entries", EntryViewSet, basename="entry")

urlpatterns = [
    path("token/", obtain_auth_token, name="token"),
    path("token/revoke/", RevokeTokenView.as_view(), name="token_revoke"),
    path("", include(router.urls)),
]
