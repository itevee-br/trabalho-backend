from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('conteudo/<int:pk>/', views.detalhe, name='detalhe'),
    path('conteudo/<int:pk>/comentar/', views.comentar, name='comentar'),
    path('comentario/<int:pk>/excluir/', views.comentario_excluir, name='comentario_excluir'),
    path('calendario/', views.calendario, name='calendario'),
    path('notificacoes/', views.notificacoes, name='notificacoes'),
    path('api/conteudos/', views.api_conteudos, name='api_conteudos'),

    # contas
    path('cadastro/', views.cadastro, name='cadastro'),
    path('login/', auth_views.LoginView.as_view(template_name='core/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # favoritos
    path('favoritos/', views.meus_favoritos, name='favoritos'),
    path('favoritos/<int:pk>/alternar/', views.alternar_favorito, name='alternar_favorito'),

    # CRUD (somente administradores)
    path('painel/', views.painel, name='painel'),
    path('painel/evento/novo/', views.EventoCriar.as_view(), name='evento_criar'),
    path('painel/evento/<int:pk>/editar/', views.EventoEditar.as_view(), name='evento_editar'),
    path('painel/curso/novo/', views.CursoCriar.as_view(), name='curso_criar'),
    path('painel/curso/<int:pk>/editar/', views.CursoEditar.as_view(), name='curso_editar'),
    path('painel/conteudo/<int:pk>/excluir/', views.ConteudoExcluir.as_view(), name='conteudo_excluir'),
]
