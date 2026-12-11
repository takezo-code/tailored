# ADR 002: Nota de compatibilidade calculada por palavras-chave, sem IA

## Status
Aceito

## Contexto
A pessoa quer saber se o currículo adaptado ficou melhor para a vaga. Se a própria IA que reescreveu
o currículo desse a nota, ela estaria corrigindo a própria prova, e a nota mudaria a cada conversa.

## Decisão
A nota é calculada pelo backend, de forma **determinística**, imitando o que um ATS simples faz:
procurar no currículo os termos da vaga.

1. Os termos vêm do título e da descrição da vaga. Ficam de fora as stopwords em português e inglês,
   os tokens sem letras (`4+`, `100%`) e os verbos genéricos de anúncio (`build`, `run`).
2. Cada termo pesa o número de vezes que aparece. Termos com cara de tecnologia pesam o dobro: os que
   têm `+`, `#` ou `.`, misturam letras e números, estão em maiúsculas ou começam com maiúscula no
   meio da frase (`C#`, `Node.js`, `S3`, `AWS`, `Kubernetes`).
3. A comparação ignora maiúsculas e acentos (`Sênior` bate com `senior`), mas a tela mostra o termo
   como foi escrito na vaga.
4. `nota = 100 × peso dos termos encontrados / peso total`, limitada aos 30 termos mais pesados.

O PDF gerado guarda a nota **antes** (currículo base) e **depois** (currículo adaptado), além dos
termos que ainda faltam.

## Consequências
- A mesma vaga e o mesmo currículo sempre dão a mesma nota, e os testes cobrem isso.
- A nota é explicável: a tela mostra exatamente quais termos bateram e quais faltam.
- Não entende sinônimos (`Postgres` e `PostgreSQL` contam como termos diferentes). Isso é
  aceitável, porque muitos ATS também não entendem.
- Nota alta não é a meta. As instruções do MCP pedem para usar um termo só quando ele for verdade
  para a pessoa.
