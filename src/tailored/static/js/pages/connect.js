import { api } from '../api.js';
import { h, LANGUAGES, pageHead, toast } from '../ui.js';

const SERVER = {
    command: 'docker',
    args: ['exec', '-i', 'tailored-app-1', 'python', '-m', 'tailored.mcp_server'],
};

const FULL_CONFIG = JSON.stringify({ mcpServers: { tailored: SERVER } }, null, 2);
const SERVER_ONLY = `"tailored": ${JSON.stringify(SERVER, null, 2)}`;

const BASE_FROM_PDF = 'Use o Tailored para montar meu currículo base a partir do texto que importei do PDF. Me mostre o resultado antes de salvar.';
const SAVE_JOB = 'Salve esta vaga no Tailored e me diga a nota do meu currículo para ela:\n\n(cole aqui o texto da vaga)';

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
                ? 'O Tailored está rodando. O Docker Desktop precisa continuar aberto enquanto você usa o Claude.'
                : 'O Tailored não respondeu. Abra o Docker Desktop e rode docker compose up na pasta do projeto.'),
            statusLine(check(Boolean(resume?.content || resume?.sourceText)), resume?.content
                ? 'Seu currículo base está salvo.'
                : resume?.sourceText
                    ? 'Você importou um PDF. Peça ao Claude para montar o currículo base a partir dele (passo 5).'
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
    const languageSelect = h('select', { 'aria-label': 'Idioma do currículo' },
        Object.entries(LANGUAGES).map(([value, label]) => h('option', { value }, label)));
    const output = h('div');
    const update = () => {
        const job = jobs.find(item => String(item.id) === jobSelect.value);
        const idiom = languageSelect.value === 'pt' ? 'português' : 'inglês';
        output.replaceChildren(copyBlock(`Use o Tailored para adaptar meu currículo base para a vaga ${job.id} (${job.title}), em ${idiom}.`));
    };
    jobSelect.addEventListener('change', update);
    languageSelect.addEventListener('change', update);
    update();
    return h('div', {},
        h('div', { class: 'grid two builder' },
            h('label', { class: 'field' }, h('span', { class: 'field-label' }, 'Para qual vaga?'), jobSelect),
            h('label', { class: 'field' }, h('span', { class: 'field-label' }, 'Em qual idioma?'), languageSelect)),
        output);
}

function step(title, ...body) {
    return h('li', { class: 'card' }, h('h2', {}, title), body);
}

function troubleshooting() {
    const item = (question, ...answer) => h('details', { class: 'faq' }, h('summary', {}, question), h('div', {}, answer));
    return h('section', { class: 'card' },
        h('h2', {}, 'Deu algum problema?'),
        item('O Tailored não aparece na lista de conectores',
            h('p', {}, 'Quase sempre é uma vírgula ou chave faltando no arquivo. Abra o arquivo de novo e compare com o bloco do passo 3. Depois de corrigir, feche o Claude Desktop pelo ícone perto do relógio (Sair) e abra de novo: fechar só a janela não basta.')),
        item('Aparece "No such container" ou "is not running"',
            h('p', {}, 'O Tailored não está rodando. Abra o Docker Desktop e, na pasta do projeto, rode:'),
            copyBlock('docker compose up -d')),
        item('Aparece "docker" não é reconhecido',
            h('p', {}, 'O Docker Desktop não está instalado ou não foi aberto desde que o computador ligou. Abra o Docker Desktop, espere ele ficar verde e reinicie o Claude Desktop.')),
        item('O Claude pede permissão toda hora',
            h('p', {}, 'É o Claude Desktop confirmando antes de usar uma ferramenta. Na primeira vez, escolha "Permitir sempre" para as ferramentas do Tailored.')),
        item('A nota não subiu muito',
            h('p', {}, 'É de propósito: o Claude só usa os termos da vaga quando eles são verdade para você. Os termos que faltam aparecem na tela Gerados; se você tiver aquela experiência, coloque no currículo base e gere de novo.')));
}

export async function render(view) {
    const [health, resume, jobs] = await Promise.all([
        api.get('/api/health').then(() => true).catch(() => false),
        api.get('/api/resume').catch(() => null),
        api.get('/api/job-postings').catch(() => []),
    ]);

    view.replaceChildren(
        pageHead('Conectar ao Claude', 'O Tailored não usa chave de API. Você liga ele ao Claude Desktop uma única vez, e a partir daí o Claude lê seu currículo e as vagas, reescreve o texto e pede ao Tailored para gerar o PDF.'),
        h('div', { class: 'connect-layout' },
            readiness(health, resume, jobs),
            h('ol', { class: 'steps' },
                step('Abra a configuração do Claude Desktop',
                    h('p', {}, 'No Claude Desktop, clique no menu ☰ no canto superior esquerdo, depois em Arquivo e em Configurações (no app em inglês: File e Settings). Também dá para apertar Ctrl + vírgula. Na lista da esquerda, clique em Desenvolvedor (Developer) e depois no botão Editar configuração (Edit Config).'),
                    h('p', {}, 'Vai abrir uma pasta com o arquivo claude_desktop_config.json. Clique nele com o botão direito, escolha Abrir com e depois Bloco de Notas.')),
                step('Veja o que tem dentro do arquivo',
                    h('p', {}, 'Se o arquivo estiver vazio ou tiver só {}, apague tudo e cole este bloco:'),
                    copyBlock(FULL_CONFIG),
                    h('p', { class: 'step-note' }, 'Se o arquivo já tiver um "mcpServers" com outros conectores, não apague nada: cole o trecho abaixo logo depois de "mcpServers": { e coloque uma vírgula no fim dele.'),
                    copyBlock(`${SERVER_ONLY},`, 'Copiar trecho')),
                step('Salve e reinicie o Claude Desktop',
                    h('p', {}, 'Salve o arquivo (Ctrl + S). Depois feche o Claude Desktop de verdade: clique com o botão direito no ícone dele perto do relógio do Windows e escolha Sair. Abra o Claude Desktop de novo.')),
                step('Confira se o Tailored apareceu',
                    h('p', {}, 'Comece uma conversa nova. Clique no botão de ferramentas e conectores, logo abaixo da caixa de mensagem: o tailored deve aparecer na lista, com 7 ferramentas. Se não aparecer, veja "Deu algum problema?" no fim da página.')),
                step('Peça a adaptação',
                    h('p', {}, 'Escolha a vaga e o idioma, copie o pedido e cole no chat. O Claude confere a nota atual, reescreve o currículo sem inventar nada e gera o PDF. O link para baixar aparece na resposta e na tela Gerados.'),
                    promptBuilder(jobs),
                    h('p', { class: 'step-note' }, 'Ainda não montou o currículo base? Importe o seu PDF na tela Currículo e peça:'),
                    copyBlock(BASE_FROM_PDF))),
            troubleshooting()));
}
