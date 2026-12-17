import json
from datetime import datetime
from pathlib import Path

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from core.models import Cidade, Conteudo, Curso, Evento, Favorito


class Command(BaseCommand):
    help = 'Importa os JSONs da versao anterior (terminal/POO) para o banco do Django.'

    def add_arguments(self, parser):
        parser.add_argument('--pasta', default='dados_antigos')
        parser.add_argument('--cidade-padrao', default='Ibirité',
                            help='Cidade usada quando o JSON antigo nao tem cidade (o antigo so tinha "local").')
        parser.add_argument('--categoria-padrao', default='educacao')

    def handle(self, *args, **o):
        pasta = Path(o['pasta'])
        padrao, _ = Cidade.objects.get_or_create(nome=o['cidade_padrao'])
        online, _ = Cidade.objects.get_or_create(nome='Online')

        # ---- conteudos ----
        for item in json.loads((pasta / 'conteudos.json').read_text(encoding='utf-8')):
            base = dict(descricao=item['descricao'], categoria=o['categoria_padrao'])
            if item['tipo'] == 'evento':
                try:
                    data = datetime.strptime(item['data'], '%d/%m/%Y').date()
                except ValueError:
                    self.stdout.write(self.style.WARNING(
                        f"IGNORADO: '{item['titulo']}' tem data inválida ({item['data']})."))
                    continue
                cidade = online if item['local'].strip().lower() == 'online' else padrao
                Evento.objects.get_or_create(titulo=item['titulo'], defaults=dict(
                    base, cidade=cidade, data=data, local=item['local']))
            else:
                Curso.objects.get_or_create(titulo=item['titulo'], defaults=dict(
                    base, cidade=online, link=item['link']))
            self.stdout.write(f"Conteúdo: {item['titulo']}")

        # ---- usuarios ----
        for u in json.loads((pasta / 'usuarios.json').read_text(encoding='utf-8')):
            if u.get('is_admin'):
                self.stdout.write(self.style.WARNING(
                    f"IGNORADO: admin '{u['nome']}' (senha fraca). Crie com: python manage.py createsuperuser"))
                continue
            user, criado = User.objects.get_or_create(username=u['nome'])
            if criado:
                user.set_password(u['senha'])  # o Django guarda so o hash
                user.save()
            for titulo in u['favoritos']:
                c = Conteudo.objects.filter(titulo=titulo).first()
                if c:
                    Favorito.objects.get_or_create(usuario=user, conteudo=c)
            self.stdout.write(f"Usuário: {user.username}")
        self.stdout.write(self.style.SUCCESS('Importação concluída.'))
