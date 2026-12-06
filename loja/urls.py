from django.urls import path
from . import views

app_name = "loja"

urlpatterns = [
    path("", views.home, name="home"),
    path("produto/<slug:slug>/", views.produto_detalhe, name="produto_detalhe"),
    path("carrinho/", views.ver_carrinho, name="ver_carrinho"),
    path("carrinho/adicionar/<int:produto_id>/", views.adicionar_carrinho, name="adicionar_carrinho"),
    path("carrinho/atualizar/<int:produto_id>/", views.atualizar_carrinho, name="atualizar_carrinho"),
    path("checkout/", views.checkout, name="checkout"),
    path("pedido/confirmado/<str:codigo>/", views.pedido_confirmado, name="pedido_confirmado"),
    path("acompanhar/", views.acompanhar_pedido, name="acompanhar_pedido"),
]
