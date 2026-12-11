# ADR 003: PDF gerado guardado no PostgreSQL

## Status
Aceito

## Contexto
Cada geração produz um PDF que a pessoa baixa depois, na tela de Gerados ou pelo link que o Claude
devolve. O arquivo pode ficar no disco, num storage de objetos ou no banco.

## Decisão
O PDF fica na tabela `generated_resumes`, numa coluna `BYTEA` carregada sob demanda (`deferred`). A
listagem não lê os bytes, que só saem do banco no endpoint de download.

## Consequências
- O registro e o arquivo são salvos na mesma transação. Não existe PDF sem registro, nem registro
  apontando para um arquivo apagado.
- Apagar o histórico ou zerar o volume do banco limpa tudo de uma vez.
- Os testes fazem rollback de tudo, inclusive dos PDFs, sem precisar limpar uma pasta.
- O servidor MCP, que roda no mesmo container, não precisa dividir uma pasta com a API.
- Os arquivos têm cerca de 15 KB. Com volume grande, valeria mover para um storage de objetos e
  guardar só a chave.
