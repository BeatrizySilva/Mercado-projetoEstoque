
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(
        template_name='login.html',
        redirect_authenticated_user=True
    ), name='login'),

    path('', views.estoque, name='estoque'),
    path('sistema/', views.ver_sistema, name='ver_sistema'),
    path('sistema/adicionar/<int:produto_id>/', views.adicionar_ao_sistema, name='adicionar_ao_sistema'),
    path('sistema/remover/<int:item_id>/', views.remover_do_sistema, name='remover_do_sistema'),
    path('produto/editar/<int:produto_id>/', views.editar_produto, name='editar_produto'),
    path('produto/novo/', views.novo_produto, name='novo_produto'),
]
