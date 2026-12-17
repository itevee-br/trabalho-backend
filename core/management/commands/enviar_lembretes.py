from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Favorito, Notificacao


class Command(BaseCommand):
    help = 'Cria lembretes para quem favoritou eventos que acontecem nos proximos dias.'

    def add_arguments(self, parser):
        parser.add_argument('--dias', type=int, default=3, help='janela de dias a frente (padrao: 3)')

    def handle(self, *args, **opts):
        hoje = timezone.localdate()
        limite = hoje + timedelta(days=opts['dias'])
        favoritos = Favorito.objects.filter(conteudo__evento__data__range=(hoje, limite)) \
            .select_related('usuario', 'conteudo__evento')
        criadas = 0
        for f in favoritos:
            e = f.conteudo.evento
            _, nova = Notificacao.objects.get_or_create(
                usuario=f.usuario, conteudo=f.conteudo, tipo='lembrete',
                defaults={'mensagem': f"Lembrete: '{e.titulo}' acontece em {e.data:%d/%m/%Y} - {e.local}."})
            criadas += nova
        self.stdout.write(self.style.SUCCESS(f'{criadas} lembrete(s) criado(s).'))
