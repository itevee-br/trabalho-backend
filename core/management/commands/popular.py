from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from core.models import Cidade, Curso, Evento

CIDADES = ['Ibirité', 'Sarzedo', 'Mário Campos', 'Barreiro (BH)', 'Belo Horizonte', 'Online']


class Command(BaseCommand):
    help = 'Cria cidades, um organizador de teste e conteudos de exemplo (o admin voce cria com createsuperuser).'

    def handle(self, *args, **opts):
        hoje = date.today()
        for nome in CIDADES:
            Cidade.objects.get_or_create(nome=nome)
        c = {n: Cidade.objects.get(nome=n) for n in CIDADES}

        org, criado = User.objects.get_or_create(username='organizador', defaults={'email': 'org@email.com'})
        if criado:
            org.set_password('senha1234'); org.save()
            self.stdout.write('Organizador criado: organizador / senha1234')

        if Evento.objects.exists() or Curso.objects.exists():
            self.stdout.write('Conteúdos já existem, nada a fazer.')
            return

        Evento.objects.create(titulo='Workshop de Python', descricao='Aprenda Python do zero.', categoria='tecnologia',
                              cidade=c['Ibirité'], data=hoje + timedelta(days=3), local='IFMG Campus Ibirité', organizador=org)
        Evento.objects.create(titulo='Feira de Livros', descricao='Troca de livros gratuita.', categoria='cultura',
                              cidade=c['Sarzedo'], data=hoje + timedelta(days=10), local='Praça Central', organizador=org)
        Evento.objects.create(titulo='Mostra de Cinema Comunitário', descricao='Exibição gratuita de documentários.',
                              categoria='lazer', cidade=c['Mário Campos'], data=hoje + timedelta(days=17), local='Centro Cultural', organizador=org)
        Curso.objects.create(titulo='Design Grátis', descricao='Introdução ao design gráfico.', categoria='profissional',
                             cidade=c['Online'], link='https://cursogratis.com/design', carga_horaria=20, organizador=org)
        Curso.objects.create(titulo='Informática Básica', descricao='Curso livre para iniciantes.', categoria='tecnologia',
                             cidade=c['Barreiro (BH)'], link='https://cursogratis.com/informatica', carga_horaria=30, organizador=org)
        self.stdout.write(self.style.SUCCESS('Cidades e conteúdos de exemplo criados.'))
