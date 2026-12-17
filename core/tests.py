from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Cidade, Comentario, Conteudo, Curso, Evento, Favorito

SENHA = 'x12345678'


class ConectaTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user('adm', password=SENHA, is_staff=True)
        self.org = User.objects.create_user('org', password=SENHA)
        self.outro = User.objects.create_user('outro', password=SENHA)
        self.ibirite = Cidade.objects.create(nome='Ibirité')
        self.online = Cidade.objects.create(nome='Online')
        self.ev = Evento.objects.create(titulo='Feira', descricao='d', categoria='cultura', cidade=self.ibirite,
                                        data=date(2026, 7, 1), local='Praça', organizador=self.org)
        self.cu = Curso.objects.create(titulo='Python', descricao='d', categoria='tecnologia', cidade=self.online,
                                       link='https://a.com', carga_horaria=10, organizador=self.org)

    def dados_evento(self, **extra):
        d = {'titulo': 'Novo', 'descricao': 'x', 'categoria': 'lazer', 'cidade': self.ibirite.pk,
             'data': '2026-08-01', 'local': 'Rua'}
        d.update(extra); return d

    def test_polimorfismo(self):
        self.assertEqual(sorted(c.especifico.tipo for c in Conteudo.objects.all()), ['Curso', 'Evento'])
        self.assertIn('Local', self.ev.exibir_detalhes())
        self.assertIn('Carga', self.cu.exibir_detalhes())

    def test_filtros_e_api(self):
        self.assertEqual(self.client.get(reverse('home')).status_code, 200)
        r = self.client.get(reverse('api_conteudos'), {'cidade': self.ibirite.pk})
        self.assertEqual(r.json()['total'], 1)
        self.assertEqual(self.client.get(reverse('api_conteudos'), {'categoria': 'tecnologia'}).json()['total'], 1)
        self.assertEqual(self.client.get(reverse('api_conteudos'), {'tipo': 'curso', 'q': 'pyth'}).json()['total'], 1)

    def test_favoritar_alternar(self):
        url = reverse('alternar_favorito', args=[self.ev.pk])
        self.client.post(url); self.assertEqual(Favorito.objects.count(), 0)  # anonimo
        self.client.login(username='outro', password=SENHA)
        self.client.post(url); self.assertEqual(Favorito.objects.count(), 1)
        self.client.post(url); self.assertEqual(Favorito.objects.count(), 0)

    def test_cadastro_exige_login_e_define_organizador(self):
        self.assertEqual(self.client.get(reverse('evento_criar')).status_code, 302)
        self.client.login(username='outro', password=SENHA)
        self.client.post(reverse('evento_criar'), self.dados_evento())
        self.assertEqual(Evento.objects.get(titulo='Novo').organizador, self.outro)

    def test_so_dono_ou_admin_edita(self):
        url = reverse('evento_editar', args=[self.ev.pk])
        self.client.login(username='outro', password=SENHA)
        self.assertEqual(self.client.post(url, self.dados_evento(titulo='Hack')).status_code, 403)
        self.client.login(username='org', password=SENHA)
        self.client.post(url, self.dados_evento(titulo='Feira 2'))
        self.assertTrue(Evento.objects.filter(titulo='Feira 2').exists())
        self.client.login(username='adm', password=SENHA)
        self.client.post(url, self.dados_evento(titulo='Feira 3'))
        self.assertTrue(Evento.objects.filter(titulo='Feira 3').exists())

    def test_excluir_e_painel(self):
        self.client.login(username='outro', password=SENHA)
        self.assertEqual(self.client.post(reverse('conteudo_excluir', args=[self.ev.pk])).status_code, 403)
        self.client.login(username='org', password=SENHA)
        self.assertContains(self.client.get(reverse('painel')), 'Feira')
        self.client.post(reverse('conteudo_excluir', args=[self.ev.pk]))
        self.assertFalse(Conteudo.objects.filter(pk=self.ev.pk).exists())

    def test_cadastro_usuario(self):
        r = self.client.post(reverse('cadastro'), {'username': 'maria', 'email': 'm@m.com',
                             'password1': 'SenhaForte#2026', 'password2': 'SenhaForte#2026'})
        self.assertEqual(r.status_code, 302)
        self.assertFalse(User.objects.get(username='maria').is_staff)


class NotificacoesCalendarioTests(TestCase):
    def setUp(self):
        self.org = User.objects.create_user('org', password=SENHA)
        self.ana = User.objects.create_user('ana', password=SENHA)
        self.cidade = Cidade.objects.create(nome='Sarzedo')

    def novo_evento(self, dias=1, titulo='Feira'):
        from datetime import timedelta
        return Evento.objects.create(titulo=titulo, descricao='d', categoria='cultura', cidade=self.cidade,
                                     data=date.today() + timedelta(days=dias), local='Praça', organizador=self.org)

    def test_signal_avisa_todos_menos_organizador(self):
        self.novo_evento()
        self.assertEqual(self.ana.notificacoes.count(), 1)
        self.assertEqual(self.org.notificacoes.count(), 0)

    def test_pagina_notificacoes_marca_como_lida(self):
        self.novo_evento()
        self.client.login(username='ana', password=SENHA)
        self.assertEqual(self.client.get(reverse('home')).context['n_nao_lidas'], 1)
        self.assertContains(self.client.get(reverse('notificacoes')), 'Novo evento')
        self.assertEqual(self.ana.notificacoes.filter(lida=False).count(), 0)

    def test_lembretes_sem_duplicar(self):
        from django.core.management import call_command
        ev = self.novo_evento(dias=2)
        far = self.novo_evento(dias=30, titulo='Longe')
        Favorito.objects.create(usuario=self.ana, conteudo=ev)
        Favorito.objects.create(usuario=self.ana, conteudo=far)
        call_command('enviar_lembretes'); call_command('enviar_lembretes')
        self.assertEqual(self.ana.notificacoes.filter(tipo='lembrete').count(), 1)

    def test_calendario(self):
        ev = self.novo_evento(dias=0, titulo='Hoje tem')
        r = self.client.get(reverse('calendario'))
        self.assertContains(r, 'Hoje tem')
        self.assertEqual(self.client.get(reverse('calendario'), {'ano': 'xx', 'mes': 99}).status_code, 200)
        r = self.client.get(reverse('calendario'), {'ano': ev.data.year, 'mes': ev.data.month, 'cidade': self.cidade.pk + 1})
        self.assertNotContains(r, 'Hoje tem')


class ComentariosTests(TestCase):
    def setUp(self):
        self.org = User.objects.create_user('org', password=SENHA)
        self.ana = User.objects.create_user('ana', password=SENHA)
        self.bia = User.objects.create_user('bia', password=SENHA)
        self.adm = User.objects.create_user('adm', password=SENHA, is_staff=True)
        cidade = Cidade.objects.create(nome='Ibirité')
        self.cu = Curso.objects.create(titulo='Python', descricao='d', categoria='tecnologia', cidade=cidade,
                                       link='https://a.com', organizador=self.org)

    def test_comentar_exige_login(self):
        url = reverse('comentar', args=[self.cu.pk])
        self.client.post(url, {'texto': 'oi'})
        self.assertEqual(Comentario.objects.count(), 0)
        self.client.login(username='ana', password=SENHA)
        self.client.post(url, {'texto': 'Curso ótimo!'})
        self.assertEqual(Comentario.objects.count(), 1)
        self.assertContains(self.client.get(reverse('detalhe', args=[self.cu.pk])), 'Curso ótimo!')
        self.client.post(url, {'texto': '   '})  # vazio nao salva
        self.assertEqual(Comentario.objects.count(), 1)

    def test_quem_pode_excluir(self):
        com = Comentario.objects.create(conteudo=self.cu, autor=self.ana, texto='x')
        url = reverse('comentario_excluir', args=[com.pk])
        self.client.login(username='bia', password=SENHA)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.client.login(username='org', password=SENHA)  # organizador do curso
        self.client.post(url)
        self.assertEqual(Comentario.objects.count(), 0)
        com = Comentario.objects.create(conteudo=self.cu, autor=self.ana, texto='y')
        self.client.login(username='ana', password=SENHA)  # autor
        self.client.post(reverse('comentario_excluir', args=[com.pk]))
        self.assertEqual(Comentario.objects.count(), 0)
