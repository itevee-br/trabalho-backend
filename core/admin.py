from django.contrib import admin

from .models import Cidade, Comentario, Curso, Evento, Favorito, Notificacao


@admin.register(Cidade)
class CidadeAdmin(admin.ModelAdmin):
    search_fields = ['nome']


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'cidade', 'categoria', 'data', 'local', 'organizador')
    list_filter = ('cidade', 'categoria', 'data')
    search_fields = ('titulo', 'descricao', 'local')
    date_hierarchy = 'data'


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'cidade', 'categoria', 'carga_horaria', 'organizador')
    list_filter = ('cidade', 'categoria')
    search_fields = ('titulo', 'descricao')


@admin.register(Favorito)
class FavoritoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'conteudo', 'criado_em')


@admin.register(Notificacao)
class NotificacaoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'tipo', 'mensagem', 'lida', 'criada_em')
    list_filter = ('tipo', 'lida')


@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):
    list_display = ('autor', 'conteudo', 'texto', 'criado_em')
    search_fields = ('texto', 'autor__username')
