from django.contrib import admin
from .models import Produto


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nome', 'categoria', 'preco', 'quantidade', 'estoque_minimo')
    list_editable = ('preco', 'quantidade', 'estoque_minimo')
    list_filter = ('categoria',)
    search_fields = ('nome', 'codigo')
    ordering = ('nome',)