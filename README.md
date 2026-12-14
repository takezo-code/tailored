<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo-dark.png">
  <img src="docs/images/logo.png" alt="Tailored" width="420">
</picture>

**Seu currículo ajustado para cada vaga, sem inventar nada.<br>A IA que você já assina reescreve, e o Tailored mede, valida e gera um PDF pronto para ATS.**

[![CI](https://github.com/takezo-code/tailored/actions/workflows/ci.yml/badge.svg)](https://github.com/takezo-code/tailored/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.167-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-server-181717)
![fpdf2](https://img.shields.io/badge/PDF-fpdf2-1E4E79)
![RapidOCR](https://img.shields.io/badge/OCR-RapidOCR-5A5A5A)
![Claude Desktop](https://img.shields.io/badge/Claude_Desktop-extensão-D97757)
![uv](https://img.shields.io/badge/uv-Astral-DE5FE9)

[Sobre](#-sobre-o-projeto) ·
[Telas](#️-telas) ·
[Funcionalidades](#-funcionalidades) ·
[Como usar](#-como-usar) ·
[API](#-explorando-a-api) ·
[Arquitetura](#-arquitetura) ·
[Decisões](#-decisões-técnicas) ·
[Testes](#-testes)

<img src="docs/images/jobs.png" alt="Tela de vagas do Tailored com a nota de compatibilidade de 38%, os termos da vaga que já aparecem no currículo e os que ainda faltam" width="860">

</div>

---

## 📌 Sobre o projeto

Mandar o mesmo currículo para todas as vagas é o jeito mais rápido de ser cortado por um **ATS**, o
sistema que filtra candidaturas antes de alguém ler. Ajustar o currículo para cada vaga funciona, mas
dá trabalho: reler a vaga, achar as palavras certas, reescrever o resumo, às vezes traduzir tudo para
o inglês.

O Tailored divide esse trabalho:

- **A IA reescreve.** O Tailored vira um conector **MCP**, e o Claude Desktop lê seu currículo e a
  vaga e propõe uma versão ajustada, no idioma que você escolher. Usa a assinatura que você já tem:
  **sem chave de API e sem custo por uso**.
- **O backend decide.** O Tailored valida o conteúdo, calcula a nota de compatibilidade **sem IA**,
  guarda o histórico e gera um PDF limpo, em uma coluna, do jeito que os ATS leem melhor.

O nome vem de *tailored*, "feito sob medida". É como se diz em inglês de um currículo ajustado para
uma vaga: *a tailored resume*.

Decisões de produto que guiaram o projeto:

- **Nunca inventar.** As instruções do conector proíbem criar cargos, empresas, datas ou habilidades.
  A nota sobe porque o texto passa a usar as palavras da vaga para coisas que a pessoa já fez.
- **A nota não vem da IA.** Quem reescreve não corrige a própria prova: a nota é calculada por
  palavras-chave, é sempre a mesma para o mesmo texto e mostra exatamente o que falta.
- **Português ou inglês, a pessoa escolhe** em cada geração. Títulos das seções e datas seguem o
  idioma.

É um projeto do meu portfólio backend, desta vez em Python: API com FastAPI, banco versionado, OCR,
geração de PDF e um servidor MCP empacotado como extensão do Claude Desktop.

---

## 🖼️ Telas

| Currículo base | Habilidades por categoria |
|---|---|
| <img src="docs/images/resume.png" alt="Formulário do currículo base com dados pessoais, links adicionados por botões de GitHub, LinkedIn e portfólio, e o painel para importar o texto de um PDF" width="420"> | <img src="docs/images/resume-skills.png" alt="Habilidades separadas em linguagens, frameworks, bancos de dados e cloud, com opções para clicar e um campo para adicionar outra" width="420"> |

| Conectar ao Claude |
|---|
| <img src="docs/images/connect.png" alt="Passo a passo para conectar o Tailored ao Claude Desktop, com a checagem do que já está pronto e o botão para baixar a extensão" width="860"> |

| Currículos gerados |
|---|
| <img src="docs/images/generated.png" alt="Histórico de currículos gerados com idioma, nota antes e depois, termos que ainda faltam e botão de baixar o PDF" width="860"> |

| PDF gerado (em inglês, para a vaga Senior Backend Engineer) |
|---|
| <img src="docs/images/generated-pdf.png" alt="Currículo em PDF de uma coluna, com nome, contato, resumo, experiência, formação, habilidades e idiomas em inglês" width="640"> |

---

## ✨ Funcionalidades

| Módulo | O que faz | Regras de negócio |
|---|---|---|
| **Currículo base** | Contato, links, resumo, experiências, projetos, formação, certificações, campeonatos, habilidades e idiomas | Um por instalação; validado campo a campo; o texto do PDF original fica salvo |
| **Links** | GitHub, LinkedIn, portfólio, GitLab, site e outros, cada um com seu botão | Cada link tem um tipo; no PDF sai só o endereço, que é o que o ATS lê |
| **Habilidades** | Seis categorias (linguagens, frameworks, bancos de dados, cloud e DevOps, ferramentas, metodologias) com opções para clicar | Categoria desconhecida é recusada; repetidas são removidas sem diferenciar maiúsculas; no PDF, uma linha por categoria |
| **Idiomas** | Nível na escala do Quadro Europeu (A1 a C2) ou nativo | Qualquer outro nível é recusado; no PDF em inglês, "Nativo" vira "Native" |
| **Projetos, certificações e campeonatos** | Mesmo modelo de adicionar e remover das experiências | Nome obrigatório; tecnologias do projeto e resultado do campeonato entram na nota de compatibilidade |
| **Importar PDF** | Lê o currículo que a pessoa já tem e preenche o formulário | Sem IA: reconhece títulos de seção em PT e EN, datas, cargos e tecnologias do catálogo. Nada é salvo até a pessoa conferir e clicar em Salvar. Só PDF, até 5 MB |
| **Vagas** | Cadastro pelo texto colado ou por um **print** da vaga | O print passa por OCR (RapidOCR) em português e inglês; no chat, o próprio Claude lê o print; descrição de até 20 mil caracteres; não exclui vaga que tem currículo gerado |
| **Compatibilidade** | Nota de 0 a 100 entre o currículo e a vaga | Palavras-chave sem stopwords; termos técnicos pesam o dobro; ignora maiúsculas e acentos; mostra o que bate e o que falta |
| **Geração do PDF** | PDF pronto para ATS no idioma escolhido | Coluna única, fonte embutida, títulos em PT ou EN; guarda a nota antes e depois e os termos que faltam; pelo Claude, o PDF vai direto para a pasta Downloads |
| **Histórico** | Lista dos currículos gerados com download | O PDF fica guardado no banco; cada geração guarda a cópia do conteúdo usado |
| **Conector MCP** | Sete ferramentas para a IA usar | Mesmas regras da API; erros de negócio voltam como mensagem para a IA corrigir |

**Fora do escopo, de propósito:** login, deploy, carta de apresentação, vários modelos visuais de
currículo e busca automática de vagas.

---

## 🚀 Como usar

### Pré-requisitos

| Ferramenta | Para quê |
|---|---|
| Windows, Linux ou macOS | Cada sistema tem o seu atalho na pasta `launchers/` |
| Git | Clonar o projeto |
| [Claude Desktop](https://claude.ai/download) | A parte de IA: o Claude reescreve o currículo usando o Tailored |

Python e bibliotecas não precisam ser instalados à mão: o atalho cuida disso.

### 1. Clonar

```bash
git clone https://github.com/takezo-code/tailored.git
```

### 2. Abrir a tela

Abra o atalho do seu sistema, dentro da pasta **`launchers/`**:

| Sistema | Atalho | Como abrir |
|---|---|---|
| Windows | `launchers/windows/Tailored.bat` | Dois cliques |
| macOS | `launchers/macos/Tailored.command` | Dois cliques (na primeira vez, clique com o botão direito → Abrir) |
| Linux | `launchers/linux/tailored.sh` | No terminal: `./launchers/linux/tailored.sh` |

O atalho sobe a tela em **http://localhost:8000** e abre o navegador na página **Comece aqui**, que
mostra os quatro passos (currículo, extensão, vaga e pedido ao Claude), marca o que já está feito e
leva direto para o que falta.

- Na primeira vez, ele instala o [uv](https://docs.astral.sh/uv/), que baixa o Python e as
  bibliotecas. Leva alguns minutos; nas próximas, abre na hora.
- Para encerrar, feche a janela do terminal.
- Se o Tailored já estiver aberto, um segundo clique só abre o navegador de novo.

### 3. Conectar ao Claude Desktop

1. Na tela do Tailored, vá em **Conectar ao Claude** e clique em **Baixar extensão**. O arquivo
   `tailored.mcpb` vai para a pasta Downloads.
2. No Claude Desktop, abra **Configurações** (`Ctrl + ,`) → **Extensões** → **Configurações
   avançadas** → **Instalar extensão…** e escolha o `tailored.mcpb`.
3. Confirme em **Instalar**. Na primeira vez, o Claude Desktop baixa o que a extensão precisa (cerca
   de 200 MB).

A extensão só entrega as ferramentas ao chat: ela não sobe a tela web. A tela e a extensão usam o
mesmo banco, então o que você salva numa aparece na outra.

### 4. Preencher o currículo e as vagas

O Tailored começa vazio. Na tela **Currículo**, preencha os seus dados ou importe o PDF do
currículo que você já tem e confira antes de salvar. Na tela **Vagas**, cole o texto da vaga ou
envie um print. Também dá para mandar a vaga direto no chat do Claude.

### 5. Pedir a adaptação

Comece uma conversa no Claude Desktop e peça:

> Use o Tailored para adaptar meu currículo base para a vaga 1, em inglês.

O Claude confere a nota atual, reescreve sem inventar nada e gera o PDF. O arquivo vai para a pasta
**Downloads** e também aparece na tela **Gerados**.

### Onde ficam os dados

| O quê | Onde | Variável para mudar |
|---|---|---|
| Banco (SQLite) | `~/.tailored/tailored.db` | `TAILORED_DATABASE_URL` |
| PDFs gerados pelo Claude | `~/Downloads` | `TAILORED_OUTPUT_DIR` |
| Endereço da tela | `http://localhost:8000` | `TAILORED_PUBLIC_URL` |

### Ferramentas do conector

| Ferramenta | O que faz |
|---|---|
| `get_base_resume` | Lê o currículo base e o texto extraído do PDF |
| `save_base_resume` | Salva o currículo estruturado (útil logo depois de importar o PDF) |
| `list_job_postings` | Lista as vagas salvas |
| `get_job_posting` | Lê uma vaga com a descrição completa |
| `save_job_posting` | Salva uma vaga colada no chat ou lida de um print pela própria IA |
| `score_match` | Calcula a nota de um currículo para uma vaga (o base, se nenhum for enviado) |
| `generate_resume` | Gera o PDF no idioma escolhido, salva na pasta Downloads e devolve a nota antes e depois |

O conector também traz instruções com o fluxo: ver a nota, reescrever sem inventar, conferir a nova
nota e gerar o PDF.

---

## 🔌 Explorando a API

Com a tela aberta, todos os endpoints estão no Swagger UI, em
**http://localhost:8000/api/docs**.

| Recurso | Endpoints |
|---|---|
| Currículo base | `GET/PUT /api/resume` · `POST /api/resume/source` (upload do PDF) |
| Vagas | `GET/POST /api/job-postings` · `POST /api/job-postings/image` (print) · `GET/DELETE /api/job-postings/{id}` |
| Compatibilidade | `GET /api/job-postings/{id}/match` |
| Currículos gerados | `GET/POST /api/generated-resumes` · `GET/DELETE /api/generated-resumes/{id}` · `GET /api/generated-resumes/{id}/pdf` |
| Extensão | `GET /api/extension` (o arquivo `tailored.mcpb`) |
| Saúde | `GET /api/health` |

### Exemplo: nota de compatibilidade

```http
GET /api/job-postings/2/match
```

```json
{
  "score": 47,
  "matchedTerms": ["Backend", "APIs", "Python", "Redis", "Docker", "GitHub", "Actions", "PostgreSQL"],
  "missingTerms": ["Engineer", "FastAPI", "CI", "CD", "English", "AWS", "Terraform", "Senior", "logistics", "Django", "Fluent", "GraphQL"]
}
```

### Exemplo: gerar o PDF

```http
POST /api/generated-resumes
Content-Type: application/json

{ "jobPostingId": 2, "language": "en", "content": { "name": "Marina Costa", "...": "..." } }
```

```json
{
  "id": 3,
  "language": "en",
  "scoreBefore": 47,
  "scoreAfter": 72,
  "missingTerms": ["FastAPI", "AWS", "Terraform", "Senior", "logistics", "Django", "GraphQL"],
  "fileName": "marina-costa-senior-backend-engineer-en.pdf",
  "downloadUrl": "/api/generated-resumes/3/pdf"
}
```

Sem `content`, o PDF sai do currículo base, sem adaptação.

### Erros

Todos os erros seguem o **Problem Details (RFC 9457)**, com mensagens em português. Erros de
validação trazem o caminho do campo:

```json
{
  "status": 400,
  "title": "Dados inválidos",
  "detail": "Um ou mais campos são inválidos",
  "errors": { "experiences.0.title": "Não pode ficar vazio", "language": "Valor inválido" }
}
```

| Status | Quando |
|---|---|
| `400` | Campo inválido, arquivo que não é PDF ou imagem, PDF sem texto, print sem texto legível |
| `404` | Vaga ou currículo gerado não existe |
| `409` | Regra de negócio: gerar sem currículo base, excluir vaga que tem currículos gerados |

---

## 🧱 Arquitetura

Monólito em camadas, organizado **por funcionalidade**. A API HTTP e o servidor MCP são duas portas
de entrada para os mesmos services, e cada uma roda no seu processo:

```
 launchers/ → navegador (HTML + CSS + JS)        Claude Desktop (extensão .mcpb)
        │  fetch / JSON                                │  stdio
        ▼                                              ▼
 ┌───────────────────────────┐           ┌───────────────────────────┐
 │ Routers FastAPI           │           │ Servidor MCP (7 tools)    │
 └─────────────┬─────────────┘           └─────────────┬─────────────┘
               └────────────────────┬──────────────────┘
                                    ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ Services   ResumeService, JobPostingService, MatchingService,
 │            DocumentService
 │   ├─ Regras puras: extract_terms, score (palavras-chave)
 │   ├─ pdfplumber (texto do PDF) · RapidOCR (OCR do print)
 │   └─ fpdf2 + DejaVu Sans (PDF pronto para ATS)
 ├──────────────────────────────────────────────────────────────┤
 │ SQLAlchemy 2.0 (modelos e consultas)
 └──────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
          SQLite em ~/.tailored  (schema versionado pelo Alembic)
```

### Modelo de dados

```mermaid
erDiagram
    JOB_POSTINGS ||--o{ GENERATED_RESUMES : "gera"

    BASE_RESUME {
        smallint id PK "sempre 1"
        json content "nullable"
        text source_text "texto do PDF, nullable"
        datetime updated_at
    }
    JOB_POSTINGS {
        bigint id PK
        varchar title
        varchar company "nullable"
        text description
        varchar source "TEXT | IMAGE"
        datetime created_at
    }
    GENERATED_RESUMES {
        bigint id PK
        bigint job_posting_id FK
        varchar language "pt | en"
        json content
        smallint score_before
        smallint score_after
        json missing_terms
        varchar file_name
        blob pdf
        datetime created_at
    }
```

### Estrutura de pastas

```
launchers/        atalhos que abrem a tela: windows/, macos/ e linux/
extension/        manifest.json e ícone da extensão do Claude Desktop
docs/             ADRs e imagens do README
tests/            pytest com SQLite e migrations aplicadas

src/tailored
├── resumes/      currículo base e leitura do PDF enviado
├── jobs/         vagas por texto ou print (OCR)
├── matching/     palavras-chave, stopwords e nota de compatibilidade
├── documents/    geração do PDF (fpdf2), fontes e títulos em PT/EN
├── migrations/   0001…0003 (schema)
├── static/       index.html, css/, img/, js/app.js, js/pages/*.js
├── desktop.py    tailored-app: aplica as migrations, sobe a tela e abre o navegador
├── mcp_server.py tailored-mcp: servidor MCP da extensão
├── extension.py  monta o arquivo .mcpb da extensão
├── errors.py     Problem Details e mensagens de validação em português
└── main.py       criação do app FastAPI
```

---

## 🧠 Decisões técnicas

| # | Decisão | Por quê |
|---|---|---|
| [001](docs/adr/001-mcp-em-vez-de-chave-de-api.md) | Servidor MCP em vez de chave de API | A IA que a pessoa já assina faz a escrita; nenhum segredo e nenhum custo por uso |
| [002](docs/adr/002-nota-por-palavras-chave.md) | Nota por palavras-chave, sem IA | Determinística, explicável e independente de quem reescreveu |
| [003](docs/adr/003-pdf-guardado-no-banco.md) | PDF guardado no banco | Registro e arquivo na mesma transação, sem pasta compartilhada |
| [004](docs/adr/004-docker-first.md) | Desenvolvimento dentro do Docker | **Substituído** pelo uso local com uv (006 e 007) |
| [005](docs/adr/005-curriculo-base-unico.md) | Um currículo base em JSON estruturado | Um formato só para API, MCP, formulário e template |
| [006](docs/adr/006-extensao-sem-docker.md) | Extensão do Claude Desktop | SQLite, fpdf2 e RapidOCR instalam pelo pip; nada de Docker para usar |
| [007](docs/adr/007-tela-web-fora-da-extensao.md) | Tela web pelos atalhos de `launchers/`, fora da extensão | A extensão não ocupa a porta 8000 toda vez que o Claude Desktop abre; a tela abre só quando a pessoa quer |

**Outras escolhas:**

- **Pydantic em todas as bordas**: o mesmo `ResumeContent` valida o formulário, a API e o que a IA
  manda pelo MCP. A API fala camelCase e o Python fala snake_case, com um `alias_generator`.
- **Restrições no banco também:** `CHECK` para idioma, origem da vaga, notas de 0 a 100 e a linha
  única do currículo base.
- **PDF carregado sob demanda** (`deferred`): a listagem nunca lê os bytes do arquivo.
- **OCR com pré-processamento**: o print é ampliado antes do RapidOCR, que lê português e inglês
  com acentos e já traz os modelos no pacote.
- **Tipagem estrita**: `mypy --strict` e `ruff` rodam no CI junto com os testes.
- **Nenhum `innerHTML`** no front: tudo é criado com `document.createElement`.

---

## 🧪 Testes

**55 testes**, rodando no GitHub Actions a cada push e em qualquer sistema operacional.

| Arquivo | O que garante |
|---|---|
| `test_keywords.py` | Extração de termos, pesos, stopwords, acentos e cálculo da nota |
| `test_resume.py` | Salvar e ler o currículo base, links, habilidades por categoria, níveis de idioma, seções novas, leitura de texto do PDF e importação como rascunho |
| `test_parsing.py` | Leitura de currículos em layouts diferentes (brasileiro, inglês, LaTeX e o próprio PDF do Tailored) para os campos do formulário |
| `test_job_postings.py` | Vagas por texto e por print (OCR de verdade), listagem e exclusão bloqueada |
| `test_matching.py` | Nota do currículo base contra uma vaga salva |
| `test_generated_resumes.py` | PDF em português e em inglês, notas antes e depois, download e histórico |
| `test_mcp_server.py` | Ferramentas expostas, fluxo completo pelo MCP, PDF salvo na pasta de saída sem sobrescrever outro e erros como mensagem para a IA |
| `test_extension.py` | Arquivo da extensão com manifesto, ícone, código, fontes e migrations, e versão igual à do pacote |
| `test_desktop.py` | O `tailored-app` não sobe um segundo servidor e só abre o navegador quando a tela está no ar |
| `test_health.py` | Health check e 404 para rota inexistente da API |

Os testes usam um banco **SQLite** novo, com as migrations aplicadas, e cada teste roda dentro de
uma transação que é desfeita no fim.

### 🛠️ Desenvolvimento

Com o [uv](https://docs.astral.sh/uv/) instalado, na pasta do projeto:

```bash
uv sync --extra dev        # cria o .venv com as dependências de desenvolvimento
uv run tailored-app        # abre a tela (o mesmo que os atalhos fazem)
uv run ruff check .        # lint
uv run ruff format --check .
uv run mypy                # tipagem estrita
uv run pytest              # testes
uv run python -m tailored.extension dist/tailored.mcpb   # gera o arquivo da extensão
```

---

## 🛠️ Tecnologias

| Camada | Tecnologias |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic v2, pydantic-settings, Uvicorn |
| Banco | SQLite, SQLAlchemy 2.0, Alembic |
| IA | Servidor MCP (SDK oficial `mcp`), empacotado como extensão `.mcpb` do Claude Desktop |
| Documentos | pdfplumber (leitura), fpdf2 (geração), RapidOCR + Pillow (OCR) |
| Front | HTML, CSS, JavaScript (ES modules) |
| Qualidade | pytest, httpx, ruff, mypy (strict) |
| Ferramentas | uv, GitHub Actions |

---

## 🔭 O que eu mudaria se este projeto crescesse?

| Tema | Hoje | Com mais usuários |
|---|---|---|
| **Usuários** | Uma pessoa, sem login | Autenticação, `user_id` nas tabelas e um currículo base por usuário |
| **Nota** | Palavras exatas, sem sinônimos | Dicionário de sinônimos (`Postgres` = `PostgreSQL`) e radicais (`construir` = `construiu`) |
| **Banco** | SQLite, um arquivo por instalação | PostgreSQL, com o mesmo modelo e as mesmas migrations |
| **PDFs** | Guardados no banco | Storage de objetos (S3, MinIO) e só a chave no banco |
| **Conector** | Extensão local do Claude Desktop | MCP por HTTP com autenticação, para usar pelo Claude na web |
| **Instalação** | Atalhos com uv para Windows, macOS e Linux | Instaladores nativos, publicados nas *releases* |
| **Modelos** | Um layout de currículo | Vários layouts, todos testados contra leitores de ATS |
| **Front** | JS puro | Framework com build e testes de interface |

---

## 👤 Autor

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/takezo-code-dark.png">
  <img src="docs/images/takezo-code.png" alt="takezo-code" width="220">
</picture>

Feito por **Gabriel Ribeiro** como parte de um portfólio de projetos backend.

[![GitHub](https://img.shields.io/badge/GitHub-takezo--code-181717?logo=github)](https://github.com/takezo-code)
