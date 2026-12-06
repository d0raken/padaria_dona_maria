from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from .models import Categoria, Pedido, Produto


class PadariaViewsTest(TestCase):
    def setUp(self):
        self.cat = Categoria.objects.create(
            nome="Pães Tradicionais", slug="paes-tradicionais"
        )
        self.prod = Produto.objects.create(
            categoria=self.cat,
            nome="Pão Francês Crocante",
            slug="pao-frances-crocante",
            descricao="Assado na hora com casca fina e miolo macio.",
            preco=Decimal("1.20"),
            estoque=50,
            fornada_quentinha=True,
        )

    def test_home_exibe_produto(self):
        resp = self.client.get(reverse("loja:home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Pão Francês Crocante")

    def test_fluxo_carrinho_e_checkout_retirada_sem_fila(self):
        self.client.post(
            reverse("loja:adicionar_carrinho", args=[self.prod.id]),
            {"quantidade": 5},
        )
        resp = self.client.post(
            reverse("loja:checkout"),
            {
                "cliente_nome": "Carlos Lima",
                "cliente_telefone": "(61) 98888-1111",
                "tipo_entrega": "RETIRADA",
                "horario_retirada": "Em 15 minutos (Expresso)",
                "observacoes": "Bem quentinho",
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Pedido.objects.count(), 1)
        pedido = Pedido.objects.first()
        self.assertEqual(pedido.total, Decimal("6.00"))
        self.assertEqual(pedido.taxa_entrega, Decimal("0.00"))
