from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Comentario, Evento, Curso


class CadastroForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email')


class EventoForm(forms.ModelForm):
    class Meta:
        model = Evento
        fields = ['titulo', 'descricao', 'categoria', 'cidade', 'data', 'local']
        widgets = {'data': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}


class CursoForm(forms.ModelForm):
    class Meta:
        model = Curso
        fields = ['titulo', 'descricao', 'categoria', 'cidade', 'link', 'carga_horaria']


class ComentarioForm(forms.ModelForm):
    class Meta:
        model = Comentario
        fields = ['texto']
        labels = {'texto': 'Seu comentário'}
        widgets = {'texto': forms.Textarea(attrs={'rows': 3, 'maxlength': 1000})}
