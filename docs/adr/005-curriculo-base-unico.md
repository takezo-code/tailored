# ADR 005: Um currículo base, guardado como JSON estruturado

## Status
Aceito

## Contexto
Toda adaptação parte do mesmo lugar: o histórico real da pessoa. Também é preciso decidir como
guardar o currículo: em texto livre, em várias tabelas ou num documento.

## Decisão
Existe **um currículo base**, numa tabela de linha única (`id = 1`, garantido por `CHECK`). O
conteúdo é um JSON validado pelo Pydantic (`ResumeContent`) e guardado em `JSONB`. O texto extraído
do PDF original fica ao lado, em `source_text`, para a IA montar o currículo estruturado.

Cada currículo gerado guarda uma **cópia** do conteúdo usado, no mesmo formato.

## Consequências
- Um formato só serve à API, ao MCP, ao formulário e ao template do PDF.
- Editar o currículo base não muda os PDFs já gerados, porque cada um guarda a própria cópia.
- O formato é fácil para a IA preencher e fácil de validar campo a campo.
- Sem login no escopo, um currículo por instalação basta. Para vários usuários, a linha única vira
  uma linha por usuário.
