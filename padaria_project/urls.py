from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Padaria da Maria — Gestão"
admin.site.site_title = "Admin Padaria da Maria"
admin.site.index_title = "Painel da Diretoria"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("loja.urls")),
]
