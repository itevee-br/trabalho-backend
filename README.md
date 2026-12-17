# IFMG Conecta — Back-end em Django

Plataforma de divulgação de cursos e eventos gratuitos na Região Metropolitana de BH
(Ibirité, Sarzedo, Mário Campos e Barreiro).

## Como rodar localmente

```bash
# 1. ambiente virtual
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. dependências
pip install -r requirements.txt

# 3. banco de dados (SQLite)
python manage.py migrate

# 4. dados iniciais: cidades da RMBH, organizador de teste e exemplos
python manage.py popular

# 4b. (opcional) importar os JSONs da versão anterior (pasta dados_antigos/)
python manage.py importar_json

# 5. administrador
python manage.py createsuperuser

# 6. servidor
python manage.py runserver
```
Site: http://127.0.0.1:8000 · Admin: http://127.0.0.1:8000/admin/
Usuário de teste criado pelo `popular`: `organizador` / `senha1234`.

Testes: `python manage.py test`

## Estrutura (`core/`)
| Arquivo | Papel |
|---|---|
| `models.py` | `Cidade`, `Conteudo` (base), `Evento`, `Curso`, `Favorito` |
| `forms.py` | formulários de cadastro e de evento/curso (ModelForm) |
| `views.py` | listagem com filtros, detalhe, favoritos, CRUD, endpoint JSON |
| `urls.py` | rotas |
| `admin.py` | painel `/admin/` com listagem, filtros e busca |
| `templates/core/` | HTML (herdam de `base.html`) |
| `management/commands/popular.py` | dados iniciais |

## Rotas
| Rota | Função | Acesso |
|---|---|---|
| `/` | lista + filtros (busca, tipo, categoria, cidade) | todos |
| `/conteudo/<id>/` | detalhe | todos |
| `/api/conteudos/` | mesma lista em JSON (mesmos filtros) | todos |
| `/cadastro/` `/login/` `/logout/` | contas | todos |
| `/favoritos/` | favoritos do usuário | logado |
| `/painel/` | meus conteúdos (admin vê todos) | logado |
| `/painel/evento/novo/`, `/painel/curso/novo/` | cadastrar | logado (vira organizador) |
| `.../editar/`, `.../excluir/` | alterar/remover | dono do conteúdo ou admin |

## Mapa POO → Django
| Versão anterior | Agora |
|---|---|
| `Conteudo` → `Evento`, `Curso` | herança de models |
| `exibir()` | `exibir_detalhes()` e `tipo` sobrescritos (polimorfismo) |
| `Usuario` / `Adm` | `User` do Django; admin = `is_staff` |
| cidade como texto | model `Cidade` (FK) |
| quem criou o conteúdo | campo `organizador` (FK para User) |
| favoritos em lista | model `Favorito` |
| notificações | `django.contrib.messages` |
| JSON | SQLite via ORM |

## Importando os JSONs da versão anterior
`python manage.py importar_json` lê `dados_antigos/conteudos.json` e `usuarios.json`.
- Como o JSON antigo não tinha cidade nem categoria, usa `--cidade-padrao` (Ibirité) e `--categoria-padrao` (educacao); locais "Online" viram a cidade Online e cursos também. Ajuste depois pelo `/admin/`.
- Eventos com data inválida (ex.: `225/06/2026`) são ignorados com aviso.
- O admin antigo (`admin/1234`) não é importado: use `createsuperuser`.
- Senhas viram hash; favoritos são ligados pelo título. Pode rodar mais de uma vez sem duplicar.
