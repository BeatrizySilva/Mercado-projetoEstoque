
from django.shortcuts import render, redirect, get_object_or_404
from django.db import models
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Produto


@login_required
def estoque(request):
    produtos = Produto.objects.all()
    busca = request.GET.get('busca', '').strip()
    filtro = request.GET.get('filtro', 'tudo')

    if busca:
        if filtro == 'nome':
            produtos = produtos.filter(nome__icontains=busca)
        elif filtro == 'codigo':
            produtos = produtos.filter(codigo__icontains=busca)
        else:
            produtos = produtos.filter(
                Q(nome__icontains=busca) | Q(codigo__icontains=busca)
            )

    sistema = request.session.get('sistema', [])

    return render(request, 'estoque.html', {
        'produtos': produtos,
        'total': Produto.objects.count(),
        'baixo': Produto.objects.filter(
            quantidade__lte=models.F('estoque_minimo')
        ).count(),
        'busca': busca,
        'filtro': filtro,
        'usuario': request.user,
        'quantidade_sistema': len(sistema),
    })


@login_required
def ver_sistema(request):
    sistema = request.session.get('sistema', [])
    busca = request.GET.get('busca', '').strip()
    filtro = request.GET.get('filtro', 'tudo')

    if busca:
        sistema = [
            i for i in sistema
            if busca.lower() in str(i.get('nome', '')).lower()
            or busca.lower() in str(i.get('codigo', '')).lower()
        ]

        if filtro == 'nome':
            sistema = [i for i in sistema if busca.lower() in str(i.get('nome', '')).lower()]
        elif filtro == 'codigo':
            sistema = [i for i in sistema if busca.lower() in str(i.get('codigo', '')).lower()]

    total = sum(float(item.get('preco', 0)) for item in sistema)

    return render(request, 'sistema.html', {
        'sistema': sistema,
        'total': total,
        'busca': busca,
        'filtro': filtro,
        'quantidade_sistema': len(request.session.get('sistema', [])),
    })


@login_required
def adicionar_ao_sistema(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)
    sistema = request.session.get('sistema', [])

    dados = {
        'id': produto.id,
        'codigo': produto.codigo,
        'nome': produto.nome,
        'categoria': produto.categoria,
        'preco': float(produto.preco),
        'quantidade': produto.quantidade,
    }

    for i, item in enumerate(sistema):
        if str(item.get('id')) == str(produto.id):
            sistema[i] = dados
            break
    else:
        sistema.append(dados)

    request.session['sistema'] = sistema
    request.session.modified = True
    messages.success(request, f'{produto.nome} atualizado no sistema!')
    return redirect('ver_sistema')


@login_required
def editar_produto(request, produto_id):
    produto = get_object_or_404(Produto, id=produto_id)

    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        codigo = request.POST.get('codigo', '').strip()
        categoria = request.POST.get('categoria', produto.categoria)
        preco = request.POST.get('preco', '').replace(',', '.').strip()

        try:
            quantidade = int(request.POST.get('quantidade', '0'))
            estoque_minimo = int(request.POST.get('estoque_minimo', '0'))

            if not nome or not codigo:
                messages.error(request, 'Nome e código são obrigatórios.')
            else:
                produto.nome = nome
                produto.codigo = codigo
                produto.categoria = categoria
                produto.preco = preco
                produto.quantidade = quantidade
                produto.estoque_minimo = estoque_minimo
                produto.save()

                sistema = request.session.get('sistema', [])
                for item in sistema:
                    if str(item.get('id')) == str(produto.id):
                        item.update({
                            'codigo': produto.codigo,
                            'nome': produto.nome,
                            'categoria': produto.categoria,
                            'preco': float(produto.preco),
                            'quantidade': produto.quantidade,
                        })

                request.session['sistema'] = sistema
                request.session.modified = True
                messages.success(request, 'Produto atualizado!')
                return redirect('ver_sistema')

        except (ValueError, TypeError):
            messages.error(request, 'Verifique os valores informados.')

    return render(request, 'editar_produto.html', {
        'produto': produto,
        'categorias': Produto.CATEGORIAS,
        'quantidade_sistema': len(request.session.get('sistema', [])),
    })


@login_required
def novo_produto(request):
    if request.method == 'POST':
        dados = {
            'nome': request.POST.get('nome', '').strip(),
            'codigo': request.POST.get('codigo', '').strip(),
            'categoria': request.POST.get('categoria', Produto.CATEGORIAS[0][0]),
            'preco': request.POST.get('preco', '0').replace(',', '.').strip(),
            'quantidade': request.POST.get('quantidade', '0').strip(),
            'estoque_minimo': request.POST.get('estoque_minimo', '0').strip(),
        }

        if not dados['nome'] or not dados['codigo']:
            messages.error(request, 'Nome e código são obrigatórios.')
        elif 'confirmar' in request.POST:
            try:
                Produto.objects.create(
                    nome=dados['nome'],
                    codigo=dados['codigo'],
                    categoria=dados['categoria'],
                    preco=dados['preco'],
                    quantidade=int(dados['quantidade']),
                    estoque_minimo=int(dados['estoque_minimo']),
                )
                messages.success(request, 'Produto cadastrado!')
                return redirect('estoque')
            except (ValueError, TypeError):
                messages.error(request, 'Verifique os valores informados.')
        else:
            return render(request, 'novo_produto.html', {
                'categorias': Produto.CATEGORIAS,
                'dados': dados,
                'confirmacao': True,
                'quantidade_sistema': len(request.session.get('sistema', [])),
            })

    return render(request, 'novo_produto.html', {
        'categorias': Produto.CATEGORIAS,
        'confirmacao': False,
        'quantidade_sistema': len(request.session.get('sistema', [])),
    })


@login_required
def remover_do_sistema(request, item_id):
    sistema = request.session.get('sistema', [])
    produto = next(
        (i for i in sistema if str(i.get('id')) == str(item_id)),
        None
    )

    if not produto:
        messages.error(request, 'Produto não encontrado.')
        return redirect('ver_sistema')

    if request.method == 'POST':
        if 'confirmar' in request.POST:
            sistema = [
                i for i in sistema
                if str(i.get('id')) != str(item_id)
            ]
            request.session['sistema'] = sistema
            request.session.modified = True
            messages.success(request, f'{produto["nome"]} removido do sistema!')

        return redirect('ver_sistema')

    return render(request, 'confirmar_remocao.html', {
        'produto': produto,
        'quantidade_sistema': len(sistema),
    })
