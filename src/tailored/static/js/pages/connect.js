import { h, pageHead, toast } from '../ui.js';

const CONFIG = {
    mcpServers: {
        tailored: {
            command: 'docker',
            args: ['exec', '-i', 'tailored-app-1', 'python', '-m', 'tailored.mcp_server'],
        },
    },
};

const EXAMPLE = 'Use o Tailored para adaptar meu currículo base para a vaga 1, em português.';

function copyBlock(text) {
    return h('div', { class: 'copy' },
        h('pre', {}, text),
        h('button', {
            type: 'button', class: 'button small',
            onclick: async () => {
                await navigator.clipboard.writeText(text);
                toast('Copiado');
            },
        }, 'Copiar'));
}

const steps = [
    ['Deixe o Tailored rodando', 'Suba o projeto com docker compose up. O conector conversa com o container tailored-app-1.'],
    ['Abra a configuração do Claude Desktop', 'Em Configurações, vá em Desenvolvedor e clique em Editar configuração. Isso abre o arquivo claude_desktop_config.json.'],
    ['Cole o conector', 'Adicione o bloco abaixo ao arquivo, salve e reinicie o Claude Desktop.'],
    ['Peça a adaptação', 'No chat, cite o número da vaga e o idioma. O Claude lê seu currículo, adapta sem inventar nada e gera o PDF.'],
];

export async function render(view) {
    view.replaceChildren(
        pageHead('Conectar ao Claude', 'O Tailored não usa chave de API. Ele vira um conector MCP, e a IA que você já usa faz a adaptação.'),
        h('ol', { class: 'steps' }, steps.map(([title, text], index) => h('li', { class: 'card' },
            h('h2', {}, title),
            h('p', {}, text),
            index === 2 ? copyBlock(JSON.stringify(CONFIG, null, 2)) : null,
            index === 3 ? copyBlock(EXAMPLE) : null))));
}
