# Learning Log

Aplicação web para registrar aprendizados por tópico. Cada conta tem seus próprios tópicos e anotações.

## Funcionalidades

- Cadastro, login e logout de usuários.
- Criação e visualização de tópicos.
- Criação e edição de anotações em cada tópico.
- API REST autenticada para consultar, criar, editar e excluir tópicos e anotações.
- Acesso às páginas de tópicos somente para usuários autenticados.
- Isolamento por proprietário: cada usuário só pode ver e alterar os tópicos e anotações que pertencem a ele.
- Interface responsiva com Bootstrap 5.3.9.

## Tecnologias

- Python 3.13
- Django 6.1.4
- Django REST Framework 3.18.3
- SQLite
- Bootstrap 5.3.9 via CDN

As versões de Python e Django acima correspondem ao ambiente em que o projeto foi validado.

## Instalação e execução local

Na raiz do projeto, crie e ative um ambiente virtual e instale o Django:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Configure uma chave local estável no ambiente. Não a salve no repositório:

```bash
export DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')"
export DJANGO_DEBUG=true
export DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

Em seguida, aplique as migrações e inicie o servidor:

```bash
python manage.py migrate
python manage.py runserver
```

A aplicação estará disponível em <http://127.0.0.1:8000/>.

Se `DJANGO_SECRET_KEY` não estiver definida em modo de desenvolvimento, o projeto gera uma chave temporária ao iniciar. Nesse caso, sessões existentes podem deixar de ser válidas após reiniciar o processo.

## Configuração para produção

Configure estas variáveis no ambiente de execução, sem incluí-las no código ou no Git:

- `DJANGO_SECRET_KEY`: chave secreta persistente e exclusiva da instalação.
- `DJANGO_DEBUG=false`: desativa o modo de depuração.
- `DJANGO_ALLOWED_HOSTS`: nomes de host permitidos, separados por vírgula, por exemplo `app.exemplo.com,www.app.exemplo.com`.

Quando `DJANGO_DEBUG` estiver desativado, a aplicação exige a chave e os hosts. Também ativa redirecionamento para HTTPS, cookies seguros e HSTS; portanto, disponibilize a aplicação por HTTPS.

## Endereços principais

| Endereço | Acesso | Descrição |
| --- | --- | --- |
| `/` | Público | Página inicial |
| `/accounts/register/` | Público | Cadastro |
| `/accounts/login/` | Público | Login |
| `/accounts/logout/` | Autenticado | Logout via formulário POST |
| `/topics/` | Autenticado | Lista os tópicos do usuário |
| `/topics/new/` | Autenticado | Cria um tópico |
| `/topics/<topic_id>/` | Dono do tópico | Exibe o tópico e suas anotações; permite adicionar anotação |
| `/topics/<topic_id>/entries/<entry_id>/edit/` | Dono do tópico | Edita uma anotação |
| `/api/token/` | Público | Obtém token de API com usuário e senha |
| `/api/token/revoke/` | Autenticado por token | Revoga o token atual |
| `/api/topics/` | Autenticado | Lista e cria tópicos do usuário |
| `/api/topics/<topic_id>/` | Dono do tópico | Consulta, altera ou exclui um tópico |
| `/api/entries/` | Autenticado | Lista e cria anotações em tópicos próprios |
| `/api/entries/<entry_id>/` | Dono do tópico | Consulta, altera ou exclui uma anotação |
| `/admin/` | Administrador | Administração do Django |

Visitantes que tentarem acessar uma página protegida serão encaminhados ao login. Tentar abrir um tópico de outra conta retorna 404.

## API REST

A API aceita autenticação por sessão do Django ou por token. Para obter um token, envie as credenciais:

```http
POST /api/token/
Content-Type: application/json

{"username": "seu_usuario", "password": "sua_senha"}
```

Use o token retornado no cabeçalho das chamadas autenticadas:

```http
Authorization: Token <token>
```

Exemplo para listar tópicos:

```bash
curl http://127.0.0.1:8000/api/topics/ \
  -H "Authorization: Token <token>"
```

Os endpoints de tópicos e anotações oferecem operações de listagem, detalhe, criação, atualização (`PUT`/`PATCH`) e exclusão (`DELETE`). A API limita cada consulta aos dados pertencentes ao usuário autenticado. O token deve ser tratado como uma senha e usado somente por HTTPS fora do ambiente local.

## Modelo de dados

- **Topic**: texto, data de criação e proprietário (usuário).
- **Entry**: texto, data de criação e tópico relacionado.

O banco SQLite local fica no arquivo `db.sqlite3`. O arquivo não é criptografado; em produção, restrinja o acesso ao banco e proteja também seus backups.

## Testes e verificações

Execute os testes dos apps:

```bash
python manage.py test accounts learning_logs
```

Verifique a configuração do Django:

```bash
python manage.py check
```

## Organização do código

- `learning_log/`: configuração do projeto e URLs principais.
- `learning_logs/`: tópicos, anotações, páginas HTML, API REST e migrações.
- `accounts/`: cadastro, login, logout e formulários de autenticação.
