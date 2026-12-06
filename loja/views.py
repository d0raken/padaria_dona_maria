from decimal import Decimal
from django.conf import settings
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import CheckoutForm
from .models import Categoria, ItemPedido, Pedido, Produto


def _obter_itens_carrinho(request):
    carrinho = request.session.get("carrinho", {})
    itens = []
    subtotal = Decimal("0.00")
    produtos = Produto.objects.filter(id__in=carrinho.keys(), ativo=True)
    mapa_produtos = {str(p.id): p for p in produtos}

    for prod_id, qtd in list(carrinho.items()):
        produto = mapa_produtos.get(str(prod_id))
        if not produto or int(qtd) <= 0:
            continue
        qtd_int = int(qtd)
        item_subtotal = produto.preco * qtd_int
        subtotal += item_subtotal
        itens.append(
            {
                "produto": produto,
                "quantidade": qtd_int,
                "subtotal": item_subtotal,
            }
        )
    return itens, subtotal


def home(request):
    categoria_slug = request.GET.get("categoria", "").strip()
    busca = request.GET.get("q", "").strip()

    categorias = Categoria.objects.all()
    produtos = Produto.objects.filter(ativo=True).select_related("categoria")

    categoria_atual = None
    if categoria_slug:
        categoria_atual = get_object_or_404(Categoria, slug=categoria_slug)
        produtos = produtos.filter(categoria=categoria_atual)

    if busca:
        produtos = produtos.filter(
            Q(nome__icontains=busca) | Q(descricao__icontains=busca)
        )

    fornadas_destaque = Produto.objects.filter(ativo=True, fornada_quentinha=True)[:4]

    return render(
        request,
        "loja/home.html",
        {
            "categorias": categorias,
            "categoria_atual": categoria_atual,
            "produtos": produtos,
            "fornadas_destaque": fornadas_destaque,
            "busca": busca,
        },
    )


def produto_detalhe(request, slug):
    produto = get_object_or_404(Produto, slug=slug, ativo=True)
    relacionados = Produto.objects.filter(
        categoria=produto.categoria, ativo=True
    ).exclude(id=produto.id)[:3]
    return render(
        request,
        "loja/produto_detalhe.html",
        {"produto": produto, "relacionados": relacionados},
    )


def adicionar_carrinho(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id, ativo=True)
    quantidade = int(request.POST.get("quantidade", 1))
    if quantidade < 1:
        quantidade = 1

    carrinho = request.session.get("carrinho", {})
    chave = str(produto.id)
    nova_qtd = carrinho.get(chave, 0) + quantidade

    if nova_qtd > produto.estoque:
        nova_qtd = produto.estoque
        messages.warning(
            request,
            f"Quantidade ajustada para o limite em estoque ({produto.estoque}) de {produto.nome}.",
        )
    else:
        messages.success(request, f"{produto.nome} adicionado ao carrinho!")

    if nova_qtd > 0:
        carrinho[chave] = nova_qtd
    request.session["carrinho"] = carrinho
    request.session.modified = True

    proximo = request.POST.get("next") or "loja:home"
    return redirect(proximo)


def atualizar_carrinho(request, produto_id):
    carrinho = request.session.get("carrinho", {})
    chave = str(produto_id)
    acao = request.POST.get("acao", "")

    if chave in carrinho:
        produto = get_object_or_404(Produto, id=produto_id)
        if acao == "aumentar":
            if carrinho[chave] < produto.estoque:
                carrinho[chave] += 1
        elif acao == "diminuir":
            carrinho[chave] -= 1
            if carrinho[chave] <= 0:
                del carrinho[chave]
        elif acao == "remover":
            del carrinho[chave]

    request.session["carrinho"] = carrinho
    request.session.modified = True
    return redirect("loja:ver_carrinho")


def ver_carrinho(request):
    itens, subtotal = _obter_itens_carrinho(request)
    return render(
        request,
        "loja/carrinho.html",
        {
            "itens": itens,
            "subtotal": subtotal,
            "taxa_entrega": Decimal(str(settings.TAXA_ENTREGA_PADRAO)),
        },
    )


@transaction.atomic
def checkout(request):
    itens, subtotal = _obter_itens_carrinho(request)
    if not itens:
        messages.info(request, "Seu carrinho está vazio. Escolha seus pães antes de finalizar.")
        return redirect("loja:home")

    taxa_padrao = Decimal(str(settings.TAXA_ENTREGA_PADRAO))

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            pedido = form.save(commit=False)
            pedido.subtotal = subtotal
            if pedido.tipo_entrega == "DELIVERY":
                pedido.taxa_entrega = taxa_padrao
                pedido.horario_retirada = ""
            else:
                pedido.taxa_entrega = Decimal("0.00")
                pedido.endereco_entrega = ""
            pedido.total = pedido.subtotal + pedido.taxa_entrega
            pedido.save()

            for item in itens:
                produto = item["produto"]
                qtd = item["quantidade"]
                ItemPedido.objects.create(
                    pedido=pedido,
                    produto=produto,
                    quantidade=qtd,
                    preco_unitario=produto.preco,
                )
                if produto.estoque >= qtd:
                    produto.estoque -= qtd
                    produto.save(update_fields=["estoque"])

            request.session["carrinho"] = {}
            request.session.modified = True
            messages.success(
                request,
                f"Pedido {pedido.codigo} registrado com sucesso! Acompanhe o preparo em tempo real.",
            )
            return redirect("loja:pedido_confirmado", codigo=pedido.codigo)
    else:
        form = CheckoutForm()

    return render(
        request,
        "loja/checkout.html",
        {
            "form": form,
            "itens": itens,
            "subtotal": subtotal,
            "taxa_padrao": taxa_padrao,
        },
    )


def pedido_confirmado(request, codigo):
    pedido = get_object_or_404(Pedido.objects.prefetch_related("itens__produto"), codigo=codigo)
    return render(request, "loja/pedido_confirmado.html", {"pedido": pedido})


def acompanhar_pedido(request):
    codigo = request.GET.get("codigo", "").strip().upper()
    pedido = None
    nao_encontrado = False
    if codigo:
        pedido = Pedido.objects.prefetch_related("itens__produto").filter(codigo=codigo).first()
        if not pedido:
            nao_encontrado = True
    ultimos_pedidos = Pedido.objects.all()[:5]
    return render(
        request,
        "loja/acompanhar_pedido.html",
        {
            "codigo": codigo,
            "pedido": pedido,
            "nao_encontrado": nao_encontrado,
            "ultimos_pedidos": ultimos_pedidos,
        },
    )
