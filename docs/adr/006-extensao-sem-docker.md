# ADR 006: Extensão do Claude Desktop, sem Docker para usar

## Status
Aceito. Substitui o [ADR 004](004-docker-first.md). A parte da tela web foi substituída pelo
[ADR 007](007-tela-web-fora-da-extensao.md).

## Contexto
Para usar o Tailored, a pessoa precisava instalar o Docker Desktop, subir o projeto, abrir o
arquivo de configuração do Claude Desktop e colar um bloco JSON. Para quem só quer adaptar o
currículo, era trabalho demais antes do primeiro uso.

Três dependências prendiam o projeto ao Docker: o PostgreSQL, o WeasyPrint (que precisa do Pango e
do HarfBuzz instalados no sistema) e o Tesseract (um programa à parte, que o pip não instala).

## Decisão
- **Banco em SQLite**, num arquivo em `~/.tailored/tailored.db`. Os campos JSON usam o tipo `JSON`
  do SQLAlchemy e as datas passam por um tipo que sempre devolve UTC.
- **PDF com fpdf2**, em Python puro, com a fonte DejaVu Sans dentro do pacote.
- **OCR com RapidOCR**, que instala pelo pip e já traz os modelos. Lê português com acentos.
- **Extensão `.mcpb`** do tipo `uv`: o Claude Desktop baixa o Python e as dependências sozinho. O
  servidor MCP aplica as migrations e sobe a tela web em `localhost:8000` enquanto o Claude Desktop
  estiver aberto.
- A API monta o arquivo da extensão na hora (`GET /api/extension`), a partir do código do projeto,
  e a tela **Conectar ao Claude** tem o botão para baixar.

## Consequências
- Para usar: baixar um arquivo, dar dois cliques e clicar em Instalar. Sem Docker, Python ou JSON.
- Print da vaga funciona pelos dois lados: no chat, o próprio Claude lê a imagem; na tela web, o
  RapidOCR lê.
- O Docker continua sendo o jeito de desenvolver e de rodar os testes, e quem preferir ainda pode
  usar o app pelo Compose.
- SQLite atende uma pessoa por instalação, que é o escopo do projeto. Com vários usuários, o caminho
  volta a ser um banco servidor.
- A primeira instalação baixa cerca de 200 MB (Python, onnxruntime e o modelo do OCR).
