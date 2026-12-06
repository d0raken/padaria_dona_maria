from decimal import Decimal
from django.core.management.base import BaseCommand
from loja.models import Categoria, Produto


class Command(BaseCommand):
    help = "Popula o banco de dados com categorias e produtos iniciais da Padaria da Maria."

    def handle(self, *args, **options):
        categorias_dados = [
            ("Pães Tradicionais", "paes-tradicionais", "Os clássicos do dia a dia sempre quentinhos."),
            ("Fermentação Natural", "fermentacao-natural", "Pães artesanais de longa maturação (levain)."),
            ("Salgados & Café da Manhã", "salgados-cafe", "Práticos para acompanhar seu café."),
            ("Bolos & Confeitaria", "bolos-confeitaria", "Receitas caseiras da padaria."),
        ]

        mapa_cat = {}
        for nome, slug, desc in categorias_dados:
            cat, _ = Categoria.objects.get_or_create(
                slug=slug, defaults={"nome": nome, "descricao": desc}
            )
            mapa_cat[slug] = cat

        produtos_dados = [
            (
                "paes-tradicionais", "Pão Francês Crocante", "pao-frances-crocante",
                "Nosso carro-chefe: fermentação controlada, casca dourada e miolo leve. Controle rigoroso de qualidade por fornada.",
                Decimal("1.10"), "unidade (50g)", 120, True, "A cada 30 min", "🥖"
            ),
            (
                "fermentacao-natural", "Pão Italiano Rústico (Levain)", "pao-italiano-rustico",
                "Fermentação natural de 24 horas, crosta caramelizada e alta digestibilidade.",
                Decimal("24.90"), "unidade (550g)", 18, True, "Fornada das 10h e 16h", "🍞"
            ),
            (
                "fermentacao-natural", "Ciabatta com Alecrim e Azeite", "ciabatta-alecrim",
                "Massa altamente hidratada com azeite extravirgem e alecrim fresco.",
                Decimal("9.50"), "unidade", 25, False, "Fornada das 11h e 17h", "🥖"
            ),
            (
                "paes-tradicionais", "Pão de Forma Integral com Grãos", "pao-forma-integral",
                "100% integral com linhaça, chia e aveia. Macio e sem conservantes.",
                Decimal("15.90"), "pacote (500g)", 30, False, "Produção diária às 7h", "🍞"
            ),
            (
                "salgados-cafe", "Pão de Queijo Mineiro (Porção c/ 6)", "pao-de-queijo-mineiro",
                "Feito com queijo Canastra meia-cura, crocante por fora e puxa-puxa por dentro.",
                Decimal("14.00"), "porção (6 un.)", 40, True, "A cada 40 min", "🧀"
            ),
            (
                "salgados-cafe", "Croissant Folhado na Manteiga", "croissant-manteiga",
                "Massa francesa laminada com manteiga pura de primeira qualidade.",
                Decimal("11.50"), "unidade", 22, True, "Fornada das 8h e 15h", "🥐"
            ),
            (
                "bolos-confeitaria", "Bolo de Cenoura com Calda de Chocolate", "bolo-cenoura-chocolate",
                "Bolo caseiro fofinho com cobertura cremosa de chocolate meio amargo.",
                Decimal("28.00"), "inteiro (700g)", 12, False, "Produção diária", "🍰"
            ),
            (
                "bolos-confeitaria", "Sonho de Creme de Baunilha", "sonho-creme-baunilha",
                "Massa leve polvilhada com açúcar e recheio generoso de creme artesanal.",
                Decimal("8.50"), "unidade", 20, False, "Fornada das 14h", "🍩"
            ),
        ]

        criados = 0
        for cat_slug, nome, slug, desc, preco, unid, est, quente, prox, emoji in produtos_dados:
            _, created = Produto.objects.get_or_create(
                slug=slug,
                defaults={
                    "categoria": mapa_cat[cat_slug],
                    "nome": nome,
                    "descricao": desc,
                    "preco": preco,
                    "unidade": unid,
                    "estoque": est,
                    "fornada_quentinha": quente,
                    "horario_proxima_fornada": prox,
                    "icone_emoji": emoji,
                },
            )
            if created:
                criados += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Catálogo pronto! {criados} novos produtos cadastrados (total: {Produto.objects.count()})."
            )
        )
