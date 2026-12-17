from django.conf import settings
from django.db import models


class Cidade(models.Model):
    """Local de realizacao (Ibirite, Sarzedo, Mario Campos, Barreiro, Online...)."""
    nome = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ['nome']
        verbose_name_plural = 'cidades'

    def __str__(self):
        return self.nome


class Conteudo(models.Model):
    """Classe base (abstracao): tudo que e divulgado na plataforma.
    Evento e Curso herdam daqui (heranca multi-tabela do Django)."""

    CATEGORIAS = [
        ('cultura', 'Cultura'),
        ('educacao', 'Educação'),
        ('tecnologia', 'Tecnologia'),
        ('lazer', 'Lazer'),
        ('saude', 'Saúde'),
        ('profissional', 'Capacitação profissional'),
    ]

    titulo = models.CharField(max_length=150)
    descricao = models.TextField()
    categoria = models.CharField(max_length=20, choices=CATEGORIAS)
    cidade = models.ForeignKey(Cidade, on_delete=models.PROTECT, related_name='conteudos')
    organizador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                    null=True, blank=True, related_name='conteudos')
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']

    def __str__(self):
        return self.titulo

    @property
    def especifico(self):
        """Devolve a instancia da subclasse (Evento ou Curso)."""
        if hasattr(self, 'evento'):
            return self.evento
        if hasattr(self, 'curso'):
            return self.curso
        return self

    @property
    def tipo(self):
        return 'Conteúdo'

    def exibir_detalhes(self):
        return self.descricao


class Evento(Conteudo):
    data = models.DateField()
    local = models.CharField(max_length=150)

    @property
    def tipo(self):  # polimorfismo
        return 'Evento'

    def exibir_detalhes(self):  # polimorfismo
        return f'{self.descricao} | Data: {self.data:%d/%m/%Y} | Local: {self.local}'


class Curso(Conteudo):
    link = models.URLField()
    carga_horaria = models.PositiveIntegerField('carga horária (h)', default=0)

    @property
    def tipo(self):  # polimorfismo
        return 'Curso'

    def exibir_detalhes(self):  # polimorfismo
        return f'{self.descricao} | Carga horária: {self.carga_horaria}h | Link: {self.link}'


class Favorito(models.Model):
    """Relacao usuario x conteudo salvo."""
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favoritos')
    conteudo = models.ForeignKey(Conteudo, on_delete=models.CASCADE, related_name='favoritado_por')
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('usuario', 'conteudo')
        ordering = ['-criado_em']

    def __str__(self):
        return f'{self.usuario} ♥ {self.conteudo}'


class Notificacao(models.Model):
    """Aviso guardado no banco para um usuario (novo conteudo, lembrete de evento)."""
    TIPOS = [('novo', 'Novo conteúdo'), ('lembrete', 'Lembrete de evento')]

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notificacoes')
    conteudo = models.ForeignKey(Conteudo, on_delete=models.CASCADE, null=True, blank=True)
    tipo = models.CharField(max_length=10, choices=TIPOS)
    mensagem = models.CharField(max_length=255)
    lida = models.BooleanField(default=False)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criada_em']
        verbose_name_plural = 'notificações'
        unique_together = ('usuario', 'conteudo', 'tipo')  # evita avisar duas vezes a mesma coisa

    def __str__(self):
        return f'{self.usuario}: {self.mensagem}'


class Comentario(models.Model):
    """Comentario de um usuario em um evento ou curso (mini forum)."""
    conteudo = models.ForeignKey(Conteudo, on_delete=models.CASCADE, related_name='comentarios')
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comentarios')
    texto = models.TextField(max_length=1000)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']

    def __str__(self):
        return f'{self.autor}: {self.texto[:40]}'
