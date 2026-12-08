from django.db import models


class Produto(models.Model):

    CATEGORIAS = [
        ('Alimentos', 'Alimentos'),
        ('Bebidas', 'Bebidas'),
        ('Higiene Pessoal', 'Higiene Pessoal'),
        ('Limpeza', 'Limpeza'),
        ('Hortifruti', 'Hortifruti'),
        ('Carnes e Aves', 'Carnes e Aves'),
        ('Frios e Laticínios', 'Frios e Laticínios'),
        ('Padaria', 'Padaria'),
        ('Congelados', 'Congelados'),
        ('Mercearia', 'Mercearia'),
        ('Pet Shop', 'Pet Shop'),
        ('Outros', 'Outros'),
    ]

    nome = models.CharField(max_length=100)
    codigo = models.CharField(max_length=20, unique=True)
    categoria = models.CharField(max_length=50, choices=CATEGORIAS)
    preco = models.DecimalField(max_digits=10, decimal_places=2)
    quantidade = models.PositiveIntegerField(default=0)
    estoque_minimo = models.PositiveIntegerField(default=5)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nome