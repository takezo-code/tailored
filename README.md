<div align="center">

# Tailored

**Seu currículo ajustado para cada vaga, sem inventar nada.<br>A IA que você já assina reescreve, e o Tailored mede, valida e gera um PDF pronto para ATS.**

[![CI](https://github.com/takezo-code/tailored/actions/workflows/ci.yml/badge.svg)](https://github.com/takezo-code/tailored/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.167-009688?logo=fastapi&logoColor=white)
![PostgreSQL 17](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-server-181717)
![WeasyPrint](https://img.shields.io/badge/PDF-WeasyPrint-1E4E79)
![Tesseract](https://img.shields.io/badge/OCR-Tesseract-5A5A5A)
![Docker](https://img.shields.io/badge/Docker-compose-2496ED?logo=docker&logoColor=white)

[Sobre](#-sobre-o-projeto) ·
[Telas](#️-telas) ·
[Funcionalidades](#-funcionalidades) ·
[Como rodar](#-como-rodar) ·
[Conectar ao Claude](#-conectar-ao-claude) ·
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

- **A IA reescreve.** O Tailored vira um conector **MCP**, e o Claude Desktop (ou outro cliente MCP)
  lê seu currículo e a vaga e propõe uma versão ajustada, no idioma que você escolher. Usa a
  assinatura que você já tem: **sem chave de API e sem custo por uso**.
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

É um projeto do meu portfólio backend, desta vez em Python: API com FastAPI, banco
versionado, OCR, geração de PDF, um servidor MCP e testes com PostgreSQL real.

---

## 🖼️ Telas

| Currículo base | Habilidades por categoria |
|---|---|
| <img src="docs/images/resume.png" alt="Formulário do currículo base com dados pessoais, links adicionados por botões de GitHub, LinkedIn e portfólio, e o painel para importar o texto de um PDF" width="420"> | <img src="docs/images/resume-skills.png" alt="Habilidades separadas em linguagens, frameworks, bancos de dados e cloud, com opções para clicar e um campo para adicionar outra" width="420"> |

| Conectar ao Claude |
|---|
| <img src="docs/images/connect.png" alt="Passo a passo para conectar o Tailored ao Claude Desktop, com a checagem do que já está pronto e o bloco de configuração para copiar" width="860"> |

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
| **Importar PDF** | Lê o currículo que a pessoa já tem e preenche o formulário: contato, links, experiências, formação, habilidades, idiomas, certificações, projetos e campeonatos | Sem IA: reconhece títulos de seção em PT e EN, datas, cargos e tecnologias do catálogo. Nada é salvo até a pessoa conferir e clicar em Salvar. Só PDF, até 5 MB |
| **Vagas** | Cadastro pelo texto colado ou por um **print** da vaga | O print passa por OCR em português e inglês; descrição de até 20 mil caracteres; não exclui vaga que tem currículo gerado |
| **Compatibilidade** | Nota de 0 a 100 entre o currículo e a vaga | Palavras-chave sem stopwords; termos técnicos pesam o dobro; ignora maiúsculas e acentos; mostra o que bate e o que falta |
| **Geração do PDF** | PDF pronto para ATS no idioma escolhido | Coluna única, fonte embutida, seções com títulos em PT ou EN; guarda a nota antes e depois e os termos que faltam |
| **Histórico** | Lista dos currículos gerados com download | O PDF fica guardado no banco; cada geração guarda a cópia do conteúdo usado |
| **Conector MCP** | Sete ferramentas para a IA usar | Mesmas regras da API; erros de negócio voltam como mensagem para a IA corrigir |

**Fora do escopo, de propósito:** login, deploy, carta de apresentação, vários modelos visuais de
currículo e busca automática de vagas.

---

## 🚀 Como rodar

### Pré-requisitos

| Ferramenta | Para quê |
|---|---|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | Sobe o PostgreSQL e a aplicação, com OCR e gerador de PDF já instalados. É o único pré-requisito |
| [Claude Desktop](https://claude.ai/download) | Só para a adaptação com IA. Sem ele, o app ainda calcula a nota e gera o PDF do currículo base |

### 1. Clonar

```bash
git clone https://github.com/takezo-code/tailored.git
cd tailored
```

### 2. Subir tudo

```bash
docker compose up --build
```

| Endereço | O que é |
|---|---|
| http://localhost:8000 | A aplicação |
| http://localhost:8000/api/docs | Documentação interativa da API (Swagger UI) |
| http://localhost:8000/api/health | Health check |

As migrations do Alembic rodam sozinhas quando o container sobe.

### 3. Dados de demonstração

O banco já nasce com um **currículo fictício** (Marina Costa, desenvolvedora backend, com um projeto,
uma certificação e um hackathon) e **duas vagas**, uma em português e uma em inglês. Dá para ver a
nota, gerar um PDF e testar o conector sem digitar nada.

### Parar e recomeçar

```bash
docker compose down      # para, mantendo os dados
docker compose down -v   # para e apaga os dados (o próximo "up" recria a demonstração)
```

### Variáveis de ambiente

| Variável | Padrão |
|---|---|
| `TAILORED_DATABASE_URL` | `postgresql+psycopg://tailored:tailored@localhost:5435/tailored` |
| `TAILORED_PUBLIC_URL` | `http://localhost:8000` (usado no link de download que o conector devolve) |

---

## 🤖 Conectar ao Claude

A tela **Conectar ao Claude** tem o passo a passo completo: confere se o Tailored está rodando,
mostra o bloco para copiar, monta o pedido para a vaga e o idioma que você escolher e explica os
problemas mais comuns. O resumo:

1. Abra o Claude Desktop e vá em **Configurações → Desenvolvedor → Editar configuração**.
2. Adicione ao `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "tailored": {
      "command": "docker",
      "args": ["exec", "-i", "tailored-app-1", "python", "-m", "tailored.mcp_server"]
    }
  }
}
```

3. Salve e feche o Claude Desktop por completo (ícone perto do relógio → **Sair**). Abra de novo e peça:

> Use o Tailored para adaptar meu currículo base para a vaga 2, em inglês.

O conector não precisa de Python na máquina: ele roda dentro do container que já está de pé.

### Ferramentas do conector

| Ferramenta | O que faz |
|---|---|
| `get_base_resume` | Lê o currículo base e o texto extraído do PDF |
| `save_base_resume` | Salva o currículo estruturado (útil logo depois de importar o PDF) |
| `list_job_postings` | Lista as vagas salvas |
| `get_job_posting` | Lê uma vaga com a descrição completa |
| `save_job_posting` | Salva uma vaga colada no chat ou lida de um print pela própria IA |
| `score_match` | Calcula a nota de um currículo para uma vaga (o base, se nenhum for enviado) |
| `generate_resume` | Gera o PDF no idioma escolhido e devolve a nota antes e depois e o link de download |

O conector também traz um prompt pronto, `tailor_resume`, e instruções com o fluxo: ver a nota, reescrever
sem inventar, conferir a nova nota e gerar o PDF.

---

## 🔌 Explorando a API

Todos os endpoints estão no Swagger UI, em `/api/docs`.

| Recurso | Endpoints |
|---|---|
| Currículo base | `GET/PUT /api/resume` · `POST /api/resume/source` (upload do PDF) |
| Vagas | `GET/POST /api/job-postings` · `POST /api/job-postings/image` (print) · `GET/DELETE /api/job-postings/{id}` |
| Compatibilidade | `GET /api/job-postings/{id}/match` |
| Currículos gerados | `GET/POST /api/generated-resumes` · `GET/DELETE /api/generated-resumes/{id}` · `GET /api/generated-resumes/{id}/pdf` |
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
de entrada para os mesmos services:

```
 Navegador (HTML + CSS + JS modules)        Claude Desktop (ou outro cliente MCP)
        │  fetch / JSON                             │  stdio (docker exec)
        ▼                                           ▼
 ┌───────────────────────────┐        ┌───────────────────────────┐
 │ Routers FastAPI           │        │ Servidor MCP (7 tools)    │
 └─────────────┬─────────────┘        └─────────────┬─────────────┘
               └──────────────────┬─────────────────┘
                                  ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ Services   ResumeService, JobPostingService, MatchingService,
 │            DocumentService
 │   ├─ Regras puras: extract_terms, score (palavras-chave)
 │   ├─ pdfplumber (texto do PDF) · Tesseract (OCR do print)
 │   └─ Jinja2 + WeasyPrint (PDF pronto para ATS)
 ├──────────────────────────────────────────────────────────────┤
 │ SQLAlchemy 2.0 (modelos e consultas)
 └──────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
               PostgreSQL 17  (schema versionado pelo Alembic)
```

### Modelo de dados

```mermaid
erDiagram
    JOB_POSTINGS ||--o{ GENERATED_RESUMES : "gera"

    BASE_RESUME {
        smallint id PK "sempre 1"
        jsonb content "nullable"
        text source_text "texto do PDF, nullable"
        timestamptz updated_at
    }
    JOB_POSTINGS {
        bigint id PK
        varchar title
        varchar company "nullable"
        text description
        varchar source "TEXT | IMAGE"
        timestamptz created_at
    }
    GENERATED_RESUMES {
        bigint id PK
        bigint job_posting_id FK
        varchar language "pt | en"
        jsonb content
        smallint score_before
        smallint score_after
        jsonb missing_terms
        varchar file_name
        bytea pdf
        timestamptz created_at
    }
```

### Estrutura de pastas

```
src/tailored
├── resumes/      currículo base e leitura do PDF enviado
├── jobs/         vagas por texto ou print (OCR)
├── matching/     palavras-chave, stopwords e nota de compatibilidade
├── documents/    geração do PDF, template ATS e títulos em PT/EN
├── static/       index.html, css/, js/app.js, js/pages/*.js
├── mcp_server.py servidor MCP com as ferramentas e as instruções
├── errors.py     Problem Details e mensagens de validação em português
└── main.py       criação do app FastAPI

migrations/       0001…0004 (schema + dados de demonstração)
tests/            pytest com PostgreSQL real
```

---

## 🧠 Decisões técnicas

| # | Decisão | Por quê |
|---|---|---|
| [001](docs/adr/001-mcp-em-vez-de-chave-de-api.md) | Servidor MCP em vez de chave de API | A IA que a pessoa já assina faz a escrita; nenhum segredo e nenhum custo por uso |
| [002](docs/adr/002-nota-por-palavras-chave.md) | Nota por palavras-chave, sem IA | Determinística, explicável e independente de quem reescreveu |
| [003](docs/adr/003-pdf-guardado-no-banco.md) | PDF guardado no PostgreSQL | Registro e arquivo na mesma transação, sem pasta compartilhada |
| [004](docs/adr/004-docker-first.md) | Desenvolvimento dentro do Docker | Tesseract e WeasyPrint sem instalação manual; PDF igual em qualquer máquina |
| [005](docs/adr/005-curriculo-base-unico.md) | Um currículo base em JSON estruturado | Um formato só para API, MCP, formulário e template |

**Outras escolhas:**

- **Pydantic em todas as bordas**: o mesmo `ResumeContent` valida o formulário, a API e o que a IA
  manda pelo MCP. A API fala camelCase e o Python fala snake_case, com um `alias_generator`.
- **Restrições no banco também:** `CHECK` para idioma, origem da vaga, notas de 0 a 100 e a linha
  única do currículo base.
- **PDF carregado sob demanda** (`deferred`): a listagem nunca lê os bytes do arquivo.
- **OCR com pré-processamento**: o print vira tons de cinza e é ampliado antes do Tesseract, que lê
  português e inglês.
- **Tipagem estrita**: `mypy --strict` e `ruff` no mesmo script que roda os testes.
- **Nenhum `innerHTML`** no front: tudo é criado com `document.createElement`.

---

## 🧪 Testes

**48 testes**, rodando no Docker e no GitHub Actions a cada push.

| Arquivo | O que garante |
|---|---|
| `test_keywords.py` | Extração de termos, pesos, stopwords, acentos e cálculo da nota |
| `test_resume.py` | Salvar e ler o currículo base, links, habilidades por categoria, níveis de idioma, seções novas, leitura de texto do PDF e importação como rascunho |
| `test_parsing.py` | Leitura de currículos em layouts diferentes (brasileiro, inglês, LaTeX e o próprio PDF do Tailored) para os campos do formulário |
| `test_job_postings.py` | Vagas por texto e por print (OCR de verdade), listagem e exclusão bloqueada |
| `test_matching.py` | Nota do currículo base contra uma vaga salva |
| `test_generated_resumes.py` | PDF em português e em inglês, notas antes e depois, download e histórico |
| `test_mcp_server.py` | Ferramentas expostas, fluxo completo pelo MCP e erros como mensagem para a IA |
| `test_health.py` | Health check e 404 para rota inexistente da API |

```bash
docker compose --profile test run --rm tests
```

O comando roda `ruff`, `ruff format --check`, `mypy --strict` e `pytest`. Os testes usam um
**PostgreSQL 17 de verdade**, com as migrations aplicadas, e cada teste roda dentro de uma transação
que é desfeita no fim.

---

## 🛠️ Tecnologias

| Camada | Tecnologias |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic v2, pydantic-settings, Uvicorn |
| Banco | PostgreSQL 17, SQLAlchemy 2.0, psycopg 3, Alembic |
| IA | Servidor MCP (SDK oficial `mcp`), usado pelo Claude Desktop |
| Documentos | pdfplumber (leitura), Jinja2 + WeasyPrint (geração), Tesseract + Pillow (OCR) |
| Front | HTML, CSS, JavaScript (ES modules) |
| Qualidade | pytest, httpx, ruff, mypy (strict) |
| Infra | Docker (multi-stage), Docker Compose, GitHub Actions |

---

## 🔭 O que eu mudaria se este projeto crescesse?

| Tema | Hoje | Com mais usuários |
|---|---|---|
| **Usuários** | Uma pessoa, sem login | Autenticação, `user_id` nas tabelas e um currículo base por usuário |
| **Nota** | Palavras exatas, sem sinônimos | Dicionário de sinônimos (`Postgres` = `PostgreSQL`) e radicais (`construir` = `construiu`) |
| **PDFs** | Guardados no PostgreSQL | Storage de objetos (S3, MinIO) e só a chave no banco |
| **Conector** | MCP local via `docker exec` | MCP por HTTP com autenticação, para usar pelo Claude na web |
| **Modelos** | Um layout de currículo | Vários layouts, todos testados contra leitores de ATS |
| **Front** | JS puro | Framework com build e testes de interface |

---

## 👤 Autor

Feito por **Gabriel Ribeiro** como parte de um portfólio de projetos backend.

[![GitHub](https://img.shields.io/badge/GitHub-takezo--code-181717?logo=github)](https://github.com/takezo-code)
