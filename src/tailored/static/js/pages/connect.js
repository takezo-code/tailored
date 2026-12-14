import { api } from '../api.js';
import { markExtensionInstalled } from '../progress.js';
import { claudeLink, h, pageHead, tailorPrompt, toast } from '../ui.js';

const BASE_FROM_PDF = 'Use o Tailored para montar meu currículo base a partir do texto que importei do PDF. Me mostre o resultado antes de salvar.';
const SAVE_JOB = 'Salve esta vaga no Tailored e me diga a nota do meu currículo para ela:\n\n(cole aqui o texto da vaga)';
const SAVE_JOB_IMAGE = 'Leia a vaga deste print, salve no Tailored e me diga a nota do meu currículo para ela.';

function copyBlock(text, label = 'Copiar') {
    return h('div', { class: 'copy' },
        h('pre', {}, text),
        h('button', {
            type: 'button', class: 'button small',
            onclick: async () => {
                try {
                    await navigator.clipboard.writeText(text);
                    toast('Copiado. Agora é só colar');
                } catch {
                    toast('Não consegui copiar. Selecione o texto e use Ctrl+C', 'error');
                }
            },
        }, label));
}

const STATUS_MARKS = { ok: '✓', pending: '!', info: 'i' };

function statusLine(state, text) {
    return h('li', { class: `status ${state}` },
        h('span', { class: 'status-mark', 'aria-hidden': 'true' }, STATUS_MARKS[state]),
        h('span', {}, text));
}

const check = ok => (ok ? 'ok' : 'pending');

function readiness(health, resume, jobs) {
    return h('section', { class: 'card' },
        h('h2', {}, 'Antes de começar'),
        h('ul', { class: 'status-list' },
            statusLine(check(health), health
                ? 'O Tailored está rodando. Para abrir esta tela de novo, use o atalho da pasta launchers, no projeto.'
                : 'O Tailored não respondeu. Abra o atalho da pasta launchers de novo.'),
            statusLine(check(Boolean(resume?.content || resume?.sourceText)), resume?.content
                ? 'Seu currículo base está salvo.'
                : resume?.sourceText
                    ? 'Você importou um PDF. Confira os campos na tela Currículo e salve, ou peça ao Claude para montar o currículo a partir dele (passo 4).'
                    : 'Você ainda não tem currículo base. Preencha a tela Currículo ou importe o seu PDF lá.'),
            statusLine(check(jobs.length > 0), jobs.length
                ? `Você tem ${jobs.length} ${jobs.length === 1 ? 'vaga salva' : 'vagas salvas'}.`
                : 'Nenhuma vaga salva ainda. Cadastre na tela Vagas ou cole a vaga direto no chat do Claude.'),
            statusLine('info', 'Você precisa do Claude Desktop instalado (o app, não o site). Se ainda não tiver, baixe em claude.ai/download.')));
}

function promptBuilder(jobs) {
    if (jobs.length === 0) {
        return h('div', {},
            h('p', {}, 'Com uma vaga salva, este passo monta o pedido para você. Por enquanto, cole a vaga no chat com este pedido:'),
            copyBlock(SAVE_JOB));
    }
    const jobSelect = h('select', { 'aria-label': 'Vaga' },
        jobs.map(job => h('option', { value: job.id }, `Vaga ${job.id}: ${job.title}${job.company ? ` (${job.company})` : ''}`)));
    const languageSelect = h('select', { 'aria-label': 'Idioma do currículo gerado' },
        h('option', { value: 'pt' }, 'PDF em português'), h('option', { value: 'en' }, 'PDF em inglês'));
    const prompt = h('p', { class: 'ask-prompt' });
    const open = h('a', { class: 'button primary' }, 'Abrir no Claude');
    const update = () => {
        const job = jobs.find(item => String(item.id) === jobSelect.value);
        const text = tailorPrompt(job, languageSelect.value);
        prompt.textContent = text;
        open.href = claudeLink(text);
    };
    jobSelect.addEventListener('change', update);
    languageSelect.addEventListener('change', update);
    update();
    return h('div', {},
        h('div', { class: 'grid two builder' },
            h('label', { class: 'field' }, h('span', { class: 'field-label' }, 'Para qual vaga?'), jobSelect),
            h('label', { class: 'field' }, h('span', { class: 'field-label' }, 'Idioma do currículo gerado'), languageSelect)),
        h('div', { class: 'ask-row' }, prompt, open));
}

function step(title, ...body) {
    return h('li', { class: 'card' }, h('h2', {}, title), body);
}

function downloadButton() {
    return h('a', { class: 'button primary download', href: '/api/extension', download: 'tailored.mcpb' }, 'Baixar extensão do Tailored');
}

function troubleshooting() {
    const item = (question, ...answer) => h('details', { class: 'faq' }, h('summary', {}, question), h('div', {}, answer));
    return h('section', { class: 'card' },
        h('h2', {}, 'Deu algum problema?'),
        item('Não achei onde instalar',
            h('p', {}, 'A extensão não entra pela tela de plugins nem pela de conectores. Use Configurações (Ctrl + vírgula), Extensões, Configurações avançadas, Instalar extensão.')),
        item('Instalei de novo e nada mudou',
            h('p', {}, 'Desinstale o Tailored em Configurações, Extensões, feche o Claude Desktop pelo ícone perto do relógio (Sair), abra de novo e instale o arquivo novo.')),
        item('A instalação está demorando',
            h('p', {}, 'Na primeira vez, o Claude Desktop baixa o Python e as bibliotecas do Tailored. Pode levar alguns minutos, dependendo da internet. Nas próximas vezes, ele abre na hora.')),
        item('O Tailored aparece com erro na lista de extensões',
            h('p', {}, 'Feche o Claude Desktop pelo ícone perto do relógio (Sair) e abra de novo: fechar só a janela não basta. Se o erro continuar, desative e ative a extensão em Configurações, Extensões.')),
        item('O Claude pede permissão toda hora',
            h('p', {}, 'É o Claude Desktop confirmando antes de usar uma ferramenta. Na primeira vez, escolha "Permitir sempre" para as ferramentas do Tailored.')),
        item('A nota não subiu muito',
            h('p', {}, 'É de propósito: o Claude só usa os termos da vaga quando eles são verdade para você. Os termos que faltam aparecem na tela Gerados; se você tiver aquela experiência, coloque no currículo base e gere de novo.')));
}

export async function render(view, { refresh }) {
    const [health, resume, jobs] = await Promise.all([
        api.get('/api/health').then(() => true).catch(() => false),
        api.get('/api/resume').catch(() => null),
        api.get('/api/job-postings').catch(() => []),
    ]);

    view.replaceChildren(
        pageHead('Conectar ao Claude', 'O Tailored não usa chave de API. Você instala a extensão no Claude Desktop uma única vez, e a partir daí o Claude lê seu currículo e as vagas, reescreve o texto e pede ao Tailored para gerar o PDF.'),
        h('div', { class: 'connect-layout' },
            readiness(health, resume, jobs),
            h('ol', { class: 'steps' },
                step('Baixe a extensão',
                    h('p', {}, 'É um arquivo só, chamado tailored.mcpb. Ele vai para a sua pasta Downloads.'),
                    downloadButton()),
                step('Instale no Claude Desktop',
                    h('p', {}, 'No Claude Desktop, abra Configurações (Ctrl + vírgula), clique em Extensões, depois em Configurações avançadas e em Instalar extensão. Escolha o arquivo tailored.mcpb e clique em Instalar.'),
                    h('p', { class: 'step-note' }, 'Na primeira vez, ele baixa o que o Tailored precisa para rodar. Isso pode levar alguns minutos. Não precisa instalar Python nem mais nada.')),
                step('Confira se o Tailored apareceu',
                    h('p', {}, 'Comece uma conversa nova. Clique no botão de ferramentas e conectores, logo abaixo da caixa de mensagem: o Tailored deve aparecer na lista, com 7 ferramentas. Se não aparecer, veja "Deu algum problema?" no fim da página.'),
                    h('button', {
                        type: 'button', class: 'button',
                        onclick: () => {
                            markExtensionInstalled();
                            toast('Anotado. Agora é só pedir a adaptação');
                            refresh();
                        },
                    }, 'O Tailored apareceu')),
                step('Peça a adaptação',
                    h('p', {}, 'Escolha a vaga e o idioma do PDF e clique em Abrir no Claude: a conversa abre com o pedido já escrito, é só enviar. O Claude confere a nota atual, reescreve o currículo sem inventar nada e gera o PDF. O PDF é salvo na sua pasta Downloads e também aparece na tela Gerados.'),
                    promptBuilder(jobs),
                    h('p', { class: 'step-note' }, 'Tem só um print ou foto da vaga? Mande a imagem no chat com este pedido:'),
                    copyBlock(SAVE_JOB_IMAGE),
                    h('p', { class: 'step-note' }, 'Ainda não montou o currículo base? Importe o seu PDF na tela Currículo e peça:'),
                    copyBlock(BASE_FROM_PDF))),
            troubleshooting()));
}
