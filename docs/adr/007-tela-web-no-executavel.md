# ADR 007: Tela web no Tailored.exe, não na extensão

## Status
Aceito. Substitui a parte da tela web do [ADR 006](006-extensao-sem-docker.md).

## Contexto
Até aqui, a extensão subia a tela web em `localhost:8000` junto com o servidor MCP. Isso tinha
dois problemas:

- A tela ficava rodando toda vez que o Claude Desktop abria, mesmo quando a pessoa só queria
  conversar.
- Para abrir a tela era preciso estar com o Claude Desktop aberto, sem um jeito óbvio de chegar
  nela.

Quem baixa o projeto também não deveria precisar de IDE nem de terminal para usar a tela.

## Decisão
- A **extensão** passa a ser só o servidor MCP: ela aplica as migrations e entrega as ferramentas ao
  chat. O `generate_resume` salva o PDF na pasta **Downloads** e devolve o caminho do arquivo, em
  vez de um link para a tela.
- A tela web ganha um **executável próprio**, o `Tailored.exe`, montado com **PyInstaller** a
  partir de `tailored.desktop`:
  - ao abrir, ele aplica as migrations, sobe o servidor e abre o navegador;
  - se o Tailored já estiver rodando, ele só abre o navegador;
  - fechar a janela encerra o servidor.
- O executável é montado como **pasta** (onedir), e não como arquivo único: o arquivo único se
  descompacta na pasta temporária do Windows a cada abertura, o que deixa a abertura mais lenta e
  ocupa espaço no disco do sistema.
- O workflow **Desktop app** monta o executável numa máquina Windows do GitHub Actions quando há
  uma tag `v*` ou quando é disparado à mão.

## Consequências
- A extensão e o executável usam o mesmo banco (`~/.tailored/tailored.db`): o que a pessoa salva na
  tela aparece para o Claude, e vice-versa.
- A pasta do executável tem algumas centenas de MB, porque leva o Python, o onnxruntime e o modelo
  do OCR.
- Uma janela de console fica aberta enquanto a tela roda. É o jeito mais simples de mostrar que o
  app está ligado e de encerrá-lo, sem precisar de um ícone na bandeja do sistema.
- O executável é só para Windows. Em outros sistemas, a tela continua rodando pelo Docker ou pelo
  `tailored-app` instalado com pip.
