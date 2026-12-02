from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("apps.comum.urls")),
    path("api/", include("apps.organizacoes.urls")),
    path("api/", include("apps.usuarios.urls")),
]
