def carrinho_context(request):
    carrinho = request.session.get("carrinho", {})
    total_itens = sum(int(qtd) for qtd in carrinho.values())
    return {"carrinho_total_itens": total_itens}
