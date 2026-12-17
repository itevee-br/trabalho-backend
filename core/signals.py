from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Curso, Evento, Notificacao


@receiver(post_save, sender=Evento)
@receiver(post_save, sender=Curso)
def notificar_novo_conteudo(sender, instance, created, raw=False, **kwargs):
    """Sempre que um evento/curso e criado, avisa todos os outros usuarios."""
    if not created or raw:
        return
    msg = f'Novo {instance.tipo.lower()}: {instance.titulo} ({instance.cidade.nome})'
    destinatarios = User.objects.filter(is_active=True).exclude(pk=instance.organizador_id)
    Notificacao.objects.bulk_create(
        [Notificacao(usuario=u, conteudo=instance, tipo='novo', mensagem=msg) for u in destinatarios]
    )
