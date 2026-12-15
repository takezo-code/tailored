<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo-dark.png">
  <img src="docs/images/logo.png" alt="Tailored" width="420">
</picture>

**O par do seu Claude para currículos.<br>Você conecta o Tailored ao Claude Desktop, escolhe a vaga, e sai um currículo ajustado para ela, pronto para ATS e sem nada inventado.**

[![CI](https://github.com/takezo-code/tailored/actions/workflows/ci.yml/badge.svg)](https://github.com/takezo-code/tailored/actions/workflows/ci.yml)
![Claude Desktop](https://img.shields.io/badge/Claude_Desktop-extensão-D97757)
![MCP](https://img.shields.io/badge/MCP-server-181717)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.167-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![uv](https://img.shields.io/badge/uv-Astral-DE5FE9)

[Sobre](#-sobre-o-projeto) ·
[Com o Claude](#-como-o-tailored-trabalha-com-o-claude) ·
[Telas](#️-telas) ·
[Como usar](#-como-usar) ·
[API](#-explorando-a-api) ·
[Desenvolvimento](#️-desenvolvimento)

<img src="docs/images/jobs.png" alt="Tela de vagas do Tailored: lista de vagas com a nota de cada uma, a fita métrica com a nota de 35, os termos que o currículo já tem e os que faltam, e o bloco para pedir a adaptação ao Claude" width="860">

</div>

---

## 📌 Sobre o projeto

Mandar o mesmo currículo para todas as vagas é o jeito mais rápido de ser cortado por um **ATS**, o
sistema que filtra candidaturas antes de alguém ler. Ajustar para cada vaga funciona, mas dá
trabalho: reler o anúncio, achar as palavras certas, reescrever o resumo, às vezes traduzir tudo.

O Tailored faz esse trabalho **junto com o Claude que você já usa**:

- **O Claude reescreve.** Com a extensão instalada no Claude Desktop, ele lê o seu currículo e a
  vaga e escreve a versão ajustada, em português ou inglês. Usa a sua assinatura: **sem chave de
  API e sem custo por uso**.
- **O Tailored mede e entrega.** Ele calcula a nota de compatibilidade **sem IA**, mostra o que
  falta, guarda o histórico e gera um PDF limpo, em uma coluna, do jeito que os ATS leem melhor.
- **Nada é inventado.** O Claude recebe a regra de nunca criar cargos, empresas, datas ou
  habilidades. A nota sobe porque o texto passa a usar as palavras da vaga para o que você já fez.

O nome vem de *tailored*, "feito sob medida": é como se diz em inglês de um currículo ajustado para
uma vaga.

---

## 🤖 Como o Tailored trabalha com o Claude

```
 Tela do Tailored                     Claude Desktop                      Você
 ────────────────                     ──────────────                      ────
 1. Currículo salvo   ──┐
 2. Vaga cadastrada   ──┼──►  "Abrir no Claude"  ──►  lê, reescreve  ──►  PDF na pasta
    nota: 54/100        │     (pedido já escrito)     e gera o PDF        Downloads
                        └──────────────────────────── nota: 54 → 81 ◄──
```

1. Você preenche o currículo **uma vez** e cadastra as vagas que te interessam (texto ou print).
2. Na tela da vaga, escolhe o idioma do PDF e clica em **Abrir no Claude**. O Claude Desktop abre
   uma conversa com o pedido pronto: é só enviar.
3. O Claude usa as ferramentas do Tailored para ler a vaga, conferir a nota, reescrever e gerar o
   PDF. O arquivo vai para a sua pasta **Downloads** e aparece na tela **Gerados**, com a nota antes
   e depois e o que ainda falta.

Também dá para fazer tudo pelo chat: mandar o print de uma vaga, pedir para montar o currículo a
partir do seu PDF antigo ou perguntar a nota de uma vaga.

> [!TIP]
> Sempre que der, cole o **texto** da vaga. Se for mandar um print, use uma imagem nítida, com o texto
> inteiro e sem cortes: print pequeno, tremido ou de baixa qualidade sai com palavras erradas e
> atrapalha a nota.

As ferramentas que o Claude recebe:

| Ferramenta | O que faz |
|---|---|
| `get_base_resume` / `save_base_resume` | Lê e salva o currículo base |
| `list_job_postings` / `get_job_posting` / `save_job_posting` | Lista, lê e salva vagas (inclusive lidas de um print pelo Claude) |
| `score_match` | Calcula a nota de um currículo para uma vaga |
| `generate_resume` | Gera o PDF, salva na pasta Downloads e devolve a nota antes e depois |

---

## 🖼️ Telas

| Conectar ao Claude | Currículo base |
|---|---|
| <img src="docs/images/connect.png" alt="Passo a passo para instalar a extensão do Tailored no Claude Desktop" width="420"> | <img src="docs/images/resume.png" alt="Formulário do currículo base com o painel para importar um PDF e a prévia do currículo ao lado, atualizando enquanto a pessoa digita" width="420"> |

| Vagas | Currículos gerados |
|---|---|
| <img src="docs/images/jobs.png" alt="Lista de vagas com a nota de cada uma, os termos da vaga que estão e que faltam no currículo e o botão para pedir a adaptação ao Claude" width="420"> | <img src="docs/images/generated.png" alt="Currículo gerado com a fita métrica mostrando a nota subindo de 54 para 81 e os termos que ainda faltam" width="420"> |

| PDF gerado |
|---|
| <img src="docs/images/generated-pdf.png" alt="Currículo adaptado em PDF de uma coluna, em português, com nome, contato, resumo, experiência, formação, habilidades e idiomas" width="420"> |

---

## 🚀 Como usar

Você precisa do **Git** e do **[Claude Desktop](https://claude.ai/download)**. Python e bibliotecas
não precisam ser instalados à mão.

**1. Clone o projeto**

```bash
git clone https://github.com/takezo-code/tailored.git
```

**2. Abra a tela** pelo atalho do seu sistema, na pasta `launchers/`:

| Sistema | Atalho | Como abrir |
|---|---|---|
| Windows | `launchers/windows/Tailored.bat` | Dois cliques |
| macOS | `launchers/macos/Tailored.command` | Dois cliques (na primeira vez: botão direito → Abrir) |
| Linux | `launchers/linux/tailored.sh` | `./launchers/linux/tailored.sh` |

A tela abre em **http://localhost:8000**, na página **Conectar ao Claude**, que mostra o que já está pronto e o passo a passo da extensão. Na
primeira vez, o atalho instala o [uv](https://docs.astral.sh/uv/) e baixa o Python (alguns
minutos). Para encerrar, feche a janela do terminal.

**3. Conecte ao Claude Desktop.** Na tela **Conectar ao Claude**, baixe a extensão
(`tailored.mcpb`). No Claude Desktop, vá em **Configurações** (`Ctrl + ,`) → **Extensões** →
**Configurações avançadas** → **Instalar extensão…** e escolha o arquivo.

**4. Preencha o currículo e cadastre uma vaga.** O Tailored começa vazio. Dá para digitar ou
importar o PDF do currículo que você já tem.

**5. Peça a adaptação** pelo botão **Abrir no Claude**, na tela da vaga.

| O quê | Onde fica | Variável para mudar |
|---|---|---|
| Banco (SQLite) | `~/.tailored/tailored.db` | `TAILORED_DATABASE_URL` |
| PDFs gerados pelo Claude | `~/Downloads` | `TAILORED_OUTPUT_DIR` |

---

## 🔌 Explorando a API

Com a tela aberta, todos os endpoints estão no Swagger UI, em **http://localhost:8000/api/docs**.

```http
GET /api/job-postings/2/match
```

```json
{
  "score": 35,
  "matchedTerms": ["Backend", "PostgreSQL", "Redis", "Docker", "GitHub", "Actions", "Python"],
  "missingTerms": ["Senior", "Engineer", "Django", "FastAPI", "CI", "CD", "AWS", "Terraform", "GraphQL",
                   "English", "hiring", "fluent", "logistics", "platforms"]
}
```

A nota vai de 0 a 100, por palavras-chave: termos técnicos pesam o dobro, e maiúsculas e acentos
são ignorados. É sempre a mesma para o mesmo texto, então quem reescreve não corrige a própria prova.

---

## 🛠️ Desenvolvimento

Com o [uv](https://docs.astral.sh/uv/) instalado, na pasta do projeto:

```bash
uv sync --extra dev        # dependências de desenvolvimento
uv run tailored-app        # abre a tela (o mesmo que os atalhos fazem)
uv run ruff check .        # lint
uv run mypy                # tipagem estrita
uv run pytest              # 55 testes
uv run python -m tailored.extension dist/tailored.mcpb   # gera a extensão
```

Os testes rodam no GitHub Actions a cada push. As decisões de arquitetura estão em
[`docs/adr`](docs/adr).

---

## 🛠️ Tecnologias

| Camada | Tecnologias |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic v2, Uvicorn |
| Banco | SQLite, SQLAlchemy 2.0, Alembic |
| IA | Servidor MCP (SDK oficial `mcp`), empacotado como extensão `.mcpb` do Claude Desktop |
| Documentos | pdfplumber (leitura), fpdf2 (geração), RapidOCR (OCR de prints) |
| Front | HTML, CSS e JavaScript, sem framework |
| Qualidade | pytest, ruff, mypy (strict), GitHub Actions |

---

## 👤 Autor

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/takezo-code-dark.png">
  <img src="docs/images/takezo-code.png" alt="takezo-code" width="220">
</picture>

Feito por **Gabriel Ribeiro** como parte de um portfólio de projetos backend.

[![GitHub](https://img.shields.io/badge/GitHub-takezo--code-181717?logo=github)](https://github.com/takezo-code)
