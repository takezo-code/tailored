# ADR 007: Tela web pelos atalhos de launchers/, fora da extensão

## Status
Aceito. Substitui a parte da tela web do [ADR 006](006-extensao-sem-docker.md).

## Contexto
Até aqui, a extensão subia a tela web em `localhost:8000` junto com o servidor MCP. Isso tinha
dois problemas:

- A tela ficava rodando toda vez que o Claude Desktop abria, mesmo quando a pessoa só queria
  conversar.
- Para abrir a tela era preciso estar com o Claude Desktop aberto, sem um jeito óbvio de chegar
  nela.

Quem clona o projeto também não deveria precisar de IDE, Docker nem terminal para abrir a tela.

## Decisão
- A **extensão** passa a ser só o servidor MCP: aplica as migrations e entrega as ferramentas ao
  chat. O `generate_resume` salva o PDF na pasta **Downloads** e devolve o caminho do arquivo, em
  vez de um link para a tela.
- A tela web abre por um **atalho por sistema**, na pasta `launchers/`: `windows/Tailored.bat`,
  `macos/Tailored.command` e `linux/tailored.sh`.
  - cada atalho chama o `tailored-app` (`tailored.desktop`) pelo **uv**;
  - se o uv não estiver instalado, o próprio atalho instala;
  - o `tailored-app` aplica as migrations, sobe o servidor e abre o navegador;
  - se o Tailored já estiver rodando, ele só abre o navegador;
  - fechar a janela encerra o servidor.
- Um executável com **PyInstaller** foi testado e descartado. A pasta dele tinha 335 MB, não cabe
  no repositório e exigiria publicar *releases*. Os atalhos têm poucas linhas e ficam visíveis
  logo ao clonar.

## Consequências
- A extensão e a tela usam o mesmo banco (`~/.tailored/tailored.db`): o que a pessoa salva na tela
  aparece para o Claude, e vice-versa.
- Na primeira vez, o uv baixa o Python e as bibliotecas (alguns minutos). Nas próximas, abre na
  hora.
- Uma janela de terminal fica aberta enquanto a tela roda. É o jeito mais simples de mostrar que o
  app está ligado e de encerrá-lo.
- Os atalhos de macOS e Linux são o mesmo script `sh`; o de macOS tem a extensão `.command` para
  abrir com dois cliques no Finder.
