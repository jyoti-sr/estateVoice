from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from complaints.views import EstateLoginView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", EstateLoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("complaints.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
