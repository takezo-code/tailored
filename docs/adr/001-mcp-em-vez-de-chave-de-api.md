# ADR 001: Servidor MCP em vez de chave de API

## Status
Aceito

## Contexto
Adaptar um currículo para uma vaga é trabalho de linguagem: reescrever o resumo, escolher quais
conquistas destacar, traduzir para o inglês. Isso pede um modelo de IA. O caminho comum seria o app
chamar uma API paga com uma chave guardada no `.env`.

Para quem clona o projeto, isso quer dizer criar uma conta de API, cadastrar um cartão e pagar por
uso, mesmo já tendo uma assinatura de IA no dia a dia.

## Decisão
O Tailored **não chama nenhum modelo**. Ele expõe as próprias funções como um **servidor MCP**
(`python -m tailored.mcp_server`, via stdio). O Claude Desktop conecta nesse servidor e faz a parte
de linguagem com a assinatura que a pessoa já tem.

O servidor oferece sete ferramentas: ler e salvar o currículo base, listar, ler e salvar vagas,
calcular a nota e gerar o PDF. Ele também traz instruções com o fluxo e a regra de nunca inventar
cargos, empresas, datas ou habilidades.

O backend continua dono das regras: valida o currículo, calcula a nota, guarda o histórico e gera o
PDF. A IA só propõe o conteúdo.

## Consequências
- Nenhuma chave, nenhum custo por uso e nenhum segredo no repositório.
- A mesma regra vale para a API HTTP e para o MCP: as ferramentas chamam os mesmos services.
- A IA pode errar o formato, mas o Pydantic recusa o conteúdo inválido e devolve a mensagem para ela
  corrigir.
- Funciona com qualquer cliente compatível com MCP, não só com o Claude Desktop.
- Sem um cliente MCP, o app ainda gera o PDF do currículo base, só não adapta o texto.
