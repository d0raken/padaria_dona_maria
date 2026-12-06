from django.contrib import admin
from .models import Categoria, ItemPedido, Pedido, Produto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nome", "slug", "descricao")
    prepopulated_fields = {"slug": ("nome",)}


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = (
        "nome",
        "categoria",
        "preco",
        "estoque",
        "fornada_quentinha",
        "horario_proxima_fornada",
        "ativo",
    )
    list_filter = ("categoria", "fornada_quentinha", "ativo")
    list_editable = ("preco", "estoque", "fornada_quentinha", "ativo")
    search_fields = ("nome", "descricao")
    prepopulated_fields = {"slug": ("nome",)}


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = ("produto", "quantidade", "preco_unitario")


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = (
        "codigo",
        "cliente_nome",
        "tipo_entrega",
        "horario_retirada",
        "total",
        "status",
        "criado_em",
    )
    list_filter = ("status", "tipo_entrega", "criado_em")
    list_editable = ("status",)
    search_fields = ("codigo", "cliente_nome", "cliente_telefone")
    readonly_fields = ("codigo", "subtotal", "taxa_entrega", "total", "criado_em")
    inlines = [ItemPedidoInline]
