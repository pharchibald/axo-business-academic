# AXÔ Business — Academic Edition

Faculdade Senac Ceará • ADS • 4º período • Projeto Integrador VII • 2026.2

**Discentes:** Pedro Henrique Alves Albuquerque, Samuel Lucas Pessoa Tabosa e Vitória Farias da Silva.

Versão acadêmica independente do AXÔ Business Professional 3.0. Não usa o Supabase, não altera a Vercel existente e não importa dados do produto comercial.

## 1. Executar no Windows (PowerShell / VS Code)

Pré-requisitos: Python 3.11–3.13 e PostgreSQL instalado localmente (ou Docker Desktop para o banco). Abra a pasta que contém `manage.py` no VS Code. Execute:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Abra `.env` e troque `DJANGO_SECRET_KEY` por uma chave gerada com:

```powershell
.\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### Banco PostgreSQL (exigência acadêmica)

No pgAdmin, conecte-se ao servidor PostgreSQL local, clique com o botão direito em Databases → Create → Database e informe `axo_academic`. No `.env`, mantenha `DB_ENGINE=postgresql`, `DB_NAME=axo_academic`, `DB_USER=postgres`, `DB_HOST=127.0.0.1`, `DB_PORT=5432` e preencha `DB_PASSWORD` com sua senha do PostgreSQL. Se seu servidor usa outra porta ou usuário, ajuste os campos. Não use credenciais do banco empresarial. Para produção, use um usuário exclusivo de menor privilégio; a conta postgres é indicada aqui somente para o laboratório local.

Alternativa se usar Docker: depois de definir uma senha nova em `DB_PASSWORD`, rode `docker compose up -d --wait` na pasta do projeto (não execute se já houver um PostgreSQL na mesma porta). O compose cria um banco novo e independente. Se necessário, use outra porta no `.env` antes de subir o container.

### Inicialização

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

Abra http://127.0.0.1:8000/ e entre com o nome de usuário e senha criados. O painel Django fica em http://127.0.0.1:8000/admin/.

### Alternativa temporária para testar sem PostgreSQL

Edite `.env` para `DB_ENGINE=sqlite`, depois repita migrate, createsuperuser e runserver. O SQLite não atende ao requisito PostgreSQL; volte a `DB_ENGINE=postgresql` e execute as migrações e crie a conta novamente antes da defesa. Os dados de um banco não são copiados ao outro.

## 2. Testes

```powershell
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
```

O PostgreSQL precisa permitir que o usuário de testes crie um banco temporário (CREATEDB). O teste usa um banco de testes separado. O pacote inclui testes de login, cadastro, CRUD, indicadores, fotos protegidas, isolamento e CSRF; eles ainda não foram executados no ambiente de geração, por indisponibilidade das dependências. Execute antes da apresentação.

## 3. Roteiro para a banca

1. Acesse a tela inicial e faça login.
2. Registre uma carteira encontrada com fotografia de teste.
3. Consulte os dados na busca e edite o nome ou local.
4. Confirme a devolução e confira a alteração no dashboard.
5. Registre um objeto descartável e demonstre a exclusão mediante confirmação.
6. Acesse `/admin/` com superusuário e mostre os objetos e usuários.
7. Mostre a tabela `objetos_objeto` no pgAdmin (sem expor dados pessoais).
8. Crie outra conta comum e valide que não consegue consultar registros e fotos da primeira, inclusive acessando as URLs diretamente.

## 4. Arquitetura e modelo ER

```mermaid
flowchart TD
  A[Navegador: templates Django, HTML e CSS] -->|HTTP + sessão + CSRF| B[Django: URLs, views, forms e autenticação]
  B -->|ORM| C[(PostgreSQL)]
  B --> D[Arquivos de imagem locais com acesso autenticado]
```

```mermaid
erDiagram
  AUTH_USER ||--o{ OBJETOS_OBJETO : registra
  AUTH_USER {
    bigint id PK
    string username
    string email
  }
  OBJETOS_OBJETO {
    bigint id PK
    bigint responsavel_id FK
    string nome
    string tipo
    string categoria
    string local
    date data_ocorrencia
    text descricao
    string foto
    datetime criado_em
    datetime atualizado_em
    datetime devolvido_em
  }
```

Camada de apresentação: `templates/` e `static/`. Camada de aplicação: `objetos/views.py`, `forms.py`, `urls.py`. Persistência: `models.py`, migrations e PostgreSQL via Django ORM. A autenticação utiliza sessões do Django e senhas armazenadas como hashes. Usuários comuns consultam apenas os próprios registros; superusuários consultam todos. Fotos são servidas por uma view autenticada, não por rota pública de media.

## 5. Limites da edição acadêmica

CSS próprio responsivo, sem dependência de Bootstrap ou bibliotecas de interface externas; JavaScript não é necessário para o fluxo principal. Não inclui multi-instituições, IA, notificações, confirmação de e-mail, recuperação de senha, auditoria ou hospedagem pública. Exclusão é física no banco para demonstrar CRUD; arquivos de fotos substituídos/excluídos podem permanecer no diretório media (limpar em rotina administrativa). O sistema é para demonstração local com registros fictícios. Para publicar, configure servidor WSGI, HTTPS, segredo forte, proteção de arquivos, limites de upload, backups e revisão de segurança. Não exponha `runserver` à internet.

## 6. GitHub (novo repositório)

Crie um repositório vazio `axo-business-django`, separado de `axo-business`. Depois de conferir `.gitignore`:

```powershell
git init
git add .
git diff --cached --name-only
git commit -m "feat: AXO Business Academic Django"
git branch -M main
git remote add origin https://github.com/pharchibald/axo-business-django.git
git push -u origin main
```

Não envie `.env`, senhas, banco SQLite ou fotos. O repositório sugerido não foi criado automaticamente.

## 7. Referências técnicas

- Django: https://docs.djangoproject.com/en/5.2/
- PostgreSQL: https://www.postgresql.org/docs/
- Projeto AXÔ Business: versão acadêmica baseada na proposta de digitalização dos achados e perdidos e na identidade da versão Professional.
