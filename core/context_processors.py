def notificacoes(request):
    """Disponibiliza {{ n_nao_lidas }} em todos os templates (sino do menu)."""
    if request.user.is_authenticated:
        return {'n_nao_lidas': request.user.notificacoes.filter(lida=False).count()}
    return {}
