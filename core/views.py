import calendar
from collections import defaultdict
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, UpdateView

from .forms import CadastroForm, ComentarioForm, CursoForm, EventoForm
from .models import Cidade, Comentario, Conteudo, Curso, Evento, Favorito


def eh_admin(user):
    return user.is_authenticated and user.is_staff


class DonoOuAdminMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Organizador mexe so no que cadastrou; admin (is_staff) mexe em tudo."""

    def test_func(self):
        u = self.request.user
        if 'pk' not in self.kwargs:  # tela de cadastro: basta estar logado
            return u.is_authenticated
        return u.is_staff or self.get_object().organizador_id == u.id


def filtrar(request):
    """Busca por titulo/descricao + filtros de tipo, categoria e cidade."""
    qs = Conteudo.objects.all()
    q = request.GET.get('q', '').strip()
    tipo = request.GET.get('tipo', '')
    categoria = request.GET.get('categoria', '')
    cidade = request.GET.get('cidade', '')

    if q:
        qs = qs.filter(Q(titulo__icontains=q) | Q(descricao__icontains=q))
    if tipo == 'evento':
        qs = qs.filter(evento__isnull=False)
    elif tipo == 'curso':
        qs = qs.filter(curso__isnull=False)
    if categoria:
        qs = qs.filter(categoria=categoria)
    if cidade:
        qs = qs.filter(cidade_id=cidade)
    return qs.select_related('evento', 'curso', 'cidade')


# ---------- Publico ----------

def home(request):
    conteudos = filtrar(request)
    favoritos_ids = set()
    if request.user.is_authenticated:
        favoritos_ids = set(request.user.favoritos.values_list('conteudo_id', flat=True))
    itens = []
    for c in conteudos:
        e = c.especifico
        e.favorito = c.pk in favoritos_ids
        itens.append(e)
    return render(request, 'core/home.html', {
        'conteudos': itens,
        'categorias': Conteudo.CATEGORIAS,
        'cidades': Cidade.objects.all(),
        'filtros': request.GET,
    })


def detalhe(request, pk):
    conteudo = get_object_or_404(Conteudo.objects.select_related('evento', 'curso'), pk=pk)
    c = conteudo.especifico
    c.favorito = request.user.is_authenticated and request.user.favoritos.filter(conteudo=conteudo).exists()
    return render(request, 'core/detalhe.html', {
        'c': c,
        'comentarios': conteudo.comentarios.select_related('autor'),
        'form': ComentarioForm(),
    })


def api_conteudos(request):
    """Endpoint JSON (mesmos filtros da home) - util para demonstrar o back-end."""
    dados = []
    for c in filtrar(request):
        e = c.especifico
        item = {
            'id': c.id, 'tipo': e.tipo, 'titulo': c.titulo, 'descricao': c.descricao,
            'categoria': c.get_categoria_display(), 'cidade': c.cidade.nome,
        }
        if e.tipo == 'Evento':
            item.update(data=e.data.isoformat(), local=e.local)
        elif e.tipo == 'Curso':
            item.update(link=e.link, carga_horaria=e.carga_horaria)
        dados.append(item)
    return JsonResponse({'total': len(dados), 'conteudos': dados}, json_dumps_params={'ensure_ascii': False})


# ---------- Contas ----------

def cadastro(request):
    form = CadastroForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()  # usuario comum (is_staff = False)
        login(request, user)
        messages.success(request, f'Conta criada com sucesso! Bem-vindo(a), {user.username}!')
        return redirect('home')
    return render(request, 'core/cadastro.html', {'form': form})


# ---------- Favoritos ----------

@login_required
def meus_favoritos(request):
    favoritos = request.user.favoritos.select_related('conteudo__evento', 'conteudo__curso')
    itens = []
    for f in favoritos:
        e = f.conteudo.especifico
        e.favorito = True
        itens.append(e)
    return render(request, 'core/favoritos.html', {'conteudos': itens})


@login_required
@require_POST
def alternar_favorito(request, pk):
    conteudo = get_object_or_404(Conteudo, pk=pk)
    fav, criado = Favorito.objects.get_or_create(usuario=request.user, conteudo=conteudo)
    if criado:
        messages.success(request, f"'{conteudo.titulo}' adicionado aos favoritos.")
    else:
        fav.delete()
        messages.info(request, f"'{conteudo.titulo}' removido dos favoritos.")
    return redirect(request.POST.get('next') or 'home')


# ---------- Organizadores / Admin (CRUD) ----------

@login_required
def painel(request):
    """Organizador ve o que cadastrou; admin ve tudo."""
    qs = Conteudo.objects.select_related('evento', 'curso', 'cidade', 'organizador')
    if not request.user.is_staff:
        qs = qs.filter(organizador=request.user)
    return render(request, 'core/painel.html', {'conteudos': qs})


class _FormMixin(DonoOuAdminMixin):
    template_name = 'core/form.html'
    success_url = reverse_lazy('painel')
    acao = ''

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo_pagina'] = self.acao
        return ctx

    def form_valid(self, form):
        if not form.instance.organizador_id:  # no cadastro, o organizador e quem esta logado
            form.instance.organizador = self.request.user
        resp = super().form_valid(form)
        messages.success(self.request, f"{self.acao}: '{self.object.titulo}' salvo com sucesso!")
        return resp


class EventoCriar(_FormMixin, CreateView):
    model, form_class, acao = Evento, EventoForm, 'Novo evento'


class EventoEditar(_FormMixin, UpdateView):
    model, form_class, acao = Evento, EventoForm, 'Editar evento'


class CursoCriar(_FormMixin, CreateView):
    model, form_class, acao = Curso, CursoForm, 'Novo curso'


class CursoEditar(_FormMixin, UpdateView):
    model, form_class, acao = Curso, CursoForm, 'Editar curso'


class ConteudoExcluir(DonoOuAdminMixin, DeleteView):
    model = Conteudo
    template_name = 'core/confirmar_exclusao.html'
    success_url = reverse_lazy('painel')

    def form_valid(self, form):
        messages.success(self.request, f"'{self.object.titulo}' excluído com sucesso!")
        return super().form_valid(form)


# ---------- Notificacoes ----------

@login_required
def notificacoes(request):
    lista = list(request.user.notificacoes.select_related('conteudo'))
    request.user.notificacoes.filter(lida=False).update(lida=True)  # abriu a pagina = leu
    return render(request, 'core/notificacoes.html', {'notificacoes': lista})


# ---------- Calendario ----------

MESES = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
         'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']


def calendario(request):
    """Calendario mensal com os eventos (cursos nao tem data). Navega por ?ano=&mes=."""
    hoje = date.today()
    try:
        ano = int(request.GET.get('ano', hoje.year))
        mes = int(request.GET.get('mes', hoje.month))
        primeiro = date(ano, mes, 1)
        if not 2000 <= ano <= 2100:
            raise ValueError
    except ValueError:
        ano, mes = hoje.year, hoje.month
        primeiro = date(ano, mes, 1)

    cidade = request.GET.get('cidade', '')
    eventos = Evento.objects.filter(data__year=ano, data__month=mes)
    if cidade:
        eventos = eventos.filter(cidade_id=cidade)

    por_dia = defaultdict(list)
    for e in eventos:
        por_dia[e.data].append(e)

    semanas = [[(dia, por_dia.get(dia, []), dia.month == mes) for dia in semana]
               for semana in calendar.Calendar(firstweekday=6).monthdatescalendar(ano, mes)]

    return render(request, 'core/calendario.html', {
        'semanas': semanas, 'hoje': hoje, 'ano': ano, 'mes': mes, 'mes_nome': MESES[mes - 1],
        'anterior': primeiro - timedelta(days=1),
        'proximo': (primeiro + timedelta(days=32)).replace(day=1),
        'cidades': Cidade.objects.all(), 'cidade': cidade,
        'total': len(eventos),
    })


# ---------- Comentarios (mini forum) ----------

@login_required
@require_POST
def comentar(request, pk):
    conteudo = get_object_or_404(Conteudo, pk=pk)
    form = ComentarioForm(request.POST)
    if form.is_valid():
        Comentario.objects.create(conteudo=conteudo, autor=request.user, texto=form.cleaned_data['texto'])
        messages.success(request, 'Comentário publicado!')
    else:
        messages.error(request, 'Escreva algo (até 1000 caracteres) antes de enviar.')
    return redirect('detalhe', pk=pk)


@login_required
@require_POST
def comentario_excluir(request, pk):
    """Quem pode apagar: o autor, o organizador do conteudo ou o admin."""
    com = get_object_or_404(Comentario.objects.select_related('conteudo'), pk=pk)
    u = request.user
    if not (u.is_staff or com.autor_id == u.id or com.conteudo.organizador_id == u.id):
        raise PermissionDenied
    conteudo_id = com.conteudo_id
    com.delete()
    messages.info(request, 'Comentário removido.')
    return redirect('detalhe', pk=conteudo_id)
