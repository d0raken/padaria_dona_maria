import uuid
from decimal import Decimal
from django.db import models


class Categoria(models.Model):
    nome = models.CharField("Nome da Categoria", max_length=80, unique=True)
    slug = models.SlugField("Identificador (URL)", max_length=90, unique=True)
    descricao = models.CharField("Descrição curta", max_length=200, blank=True)

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Produto(models.Model):
    categoria = models.ForeignKey(
        Categoria, on_delete=models.CASCADE, related_name="produtos", verbose_name="Categoria"
    )
    nome = models.CharField("Nome do Produto", max_length=120)
    slug = models.SlugField("Slug", max_length=130, unique=True)
    descricao = models.TextField("Descrição")
    preco = models.DecimalField("Preço (R$)", max_digits=8, decimal_places=2)
    unidade = models.CharField("Unidade", max_length=30, default="unidade")
    estoque = models.PositiveIntegerField("Estoque disponível", default=20)
    fornada_quentinha = models.BooleanField(
        "Fornada Quentinha (Destaque)", default=False,
        help_text="Marca o produto como recém-saído do forno na vitrine."
    )
    horario_proxima_fornada = models.CharField(
        "Próxima Fornada", max_length=40, default="A cada 40 min", blank=True
    )
    icone_emoji = models.CharField("Ícone Visual", max_length=10, default="🥖")
    ativo = models.BooleanField("Ativo na vitrine", default=True)
    criado_em = models.DateTimeField("Criado em", auto_now_add=True)

    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"
        ordering = ["-fornada_quentinha", "nome"]

    def __str__(self):
        return f"{self.nome} (R$ {self.preco:.2f})"


def gerar_codigo_pedido():
    return f"PM-{uuid.uuid4().hex[:6].upper()}"


class Pedido(models.Model):
    TIPO_ENTREGA_CHOICES = [
        ("RETIRADA", "Retirada Expressa no Balcão (Sem Fila)"),
        ("DELIVERY", "Entrega em Domicílio (Delivery)"),
    ]

    STATUS_CHOICES = [
        ("RECEBIDO", "Pedido Recebido"),
        ("PREPARO", "Em Preparo / No Forno"),
        ("PRONTO", "Pronto para Retirada Expressa"),
        ("ROTA", "Saiu para Entrega"),
        ("CONCLUIDO", "Concluído"),
        ("CANCELADO", "Cancelado"),
    ]

    codigo = models.CharField(
        "Código do Pedido", max_length=12, unique=True, default=gerar_codigo_pedido
    )
    cliente_nome = models.CharField("Nome Completo", max_length=120)
    cliente_telefone = models.CharField("WhatsApp / Telefone", max_length=25)
    tipo_entrega = models.CharField(
        "Modalidade", max_length=15, choices=TIPO_ENTREGA_CHOICES, default="RETIRADA"
    )
    horario_retirada = models.CharField(
        "Horário Previsto de Retirada", max_length=40, blank=True,
        help_text="Preenchido quando o cliente opta por Retirada Expressa."
    )
    endereco_entrega = models.TextField(
        "Endereço de Entrega", blank=True,
        help_text="Obrigatório para pedidos via Delivery."
    )
    observacoes = models.TextField("Observações", blank=True)
    subtotal = models.DecimalField("Subtotal (R$)", max_digits=10, decimal_places=2, default=Decimal("0.00"))
    taxa_entrega = models.DecimalField("Taxa de Entrega (R$)", max_digits=8, decimal_places=2, default=Decimal("0.00"))
    total = models.DecimalField("Total (R$)", max_digits=10, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField("Status", max_length=15, choices=STATUS_CHOICES, default="RECEBIDO")
    criado_em = models.DateTimeField("Data/Hora do Pedido", auto_now_add=True)

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ["-criado_em"]

    def __str__(self):
        return f"{self.codigo} — {self.cliente_nome} ({self.get_status_display()})"


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="itens")
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT)
    quantidade = models.PositiveIntegerField("Quantidade", default=1)
    preco_unitario = models.DecimalField("Preço Unitário (R$)", max_digits=8, decimal_places=2)

    class Meta:
        verbose_name = "Item do Pedido"
        verbose_name_plural = "Itens do Pedido"

    @property
    def subtotal(self):
        return self.quantidade * self.preco_unitario

    def __str__(self):
        return f"{self.quantidade}x {self.produto.nome}"
