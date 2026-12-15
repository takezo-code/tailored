# ADR 004: Desenvolvimento dentro do Docker

## Status
Substituído. O uso passou para a extensão ([ADR 006](006-extensao-sem-docker.md)) e a tela web para o
os atalhos de `launchers/` ([ADR 007](007-tela-web-fora-da-extensao.md)). O desenvolvimento e os testes passaram a
rodar com o uv, direto na máquina, e os arquivos do Docker saíram do projeto.

## Contexto
O Tailored depende de bibliotecas do sistema: o WeasyPrint precisa do Pango e do HarfBuzz para gerar
o PDF, e o OCR precisa do Tesseract com os idiomas português e inglês. No Windows, instalar isso é a
parte mais difícil do projeto, e cada máquina acaba com versões diferentes.

## Decisão
O Docker é o único pré-requisito. O `Dockerfile` tem dois estágios a partir da mesma base:

- `dev`: instala as dependências de desenvolvimento e roda `scripts/check.sh` (ruff, ruff format,
  mypy strict e pytest);
- `runtime`: instala só o pacote, usa um usuário sem privilégios, aplica as migrations do Alembic e
  sobe o Uvicorn.

O Compose sobe o PostgreSQL, a aplicação e, no perfil `test`, o container de testes com um banco
separado (`tailored_test`). O GitHub Actions roda o mesmo `scripts/check.sh`.

## Consequências
- `docker compose up` basta para usar o app, e `docker compose --profile test run --rm tests` basta
  para rodar todas as verificações.
- O PDF sai igual em qualquer máquina, porque a fonte (DejaVu Sans) vem da imagem.
- O conector MCP roda com `docker exec` no container que já está de pé, sem Python na máquina.
- O primeiro build demora, porque baixa as bibliotecas do sistema.
