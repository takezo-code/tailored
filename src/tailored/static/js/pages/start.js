import { markExtensionInstalled } from '../progress.js';
import { formatDateTime, h } from '../ui.js';

const link = (href, label, primary) => h('a', { class: primary ? 'button primary' : 'button', href }, label);

const STAGES = {
    resume: {
        title: 'Preencha o seu currículo',
        todo: 'É a base de tudo. Preencha os seus dados ou importe o PDF do currículo que você já tem e confira antes de salvar.',
        done: ({ resume }) => `Salvo em ${formatDateTime(resume.updatedAt)}.`,
        actions: () => [link('#resume', 'Preencher currículo', true)],
        doneLink: ['#resume', 'Editar'],
    },
    connect: {
        title: 'Conecte o Tailored ao Claude Desktop',
        todo: 'Baixe a extensão e instale no Claude Desktop em Configurações, Extensões, Configurações avançadas, Instalar extensão. Só precisa fazer uma vez.',
        done: () => 'Extensão instalada.',
        actions: refresh => [
            link('#connect', 'Ver como instalar', true),
            h('button', { type: 'button', class: 'button', onclick: () => { markExtensionInstalled(); refresh(); } }, 'Já instalei'),
        ],
        doneLink: ['#connect', 'Ver instruções'],
    },
    job: {
        title: 'Cadastre a vaga que você quer',
        todo: 'Cole o texto do anúncio ou envie um print. O Tailored mostra na hora quanto o seu currículo combina com ela.',
        done: ({ jobs }) => `${jobs.length} ${jobs.length === 1 ? 'vaga salva' : 'vagas salvas'}.`,
        actions: () => [link('#jobs', 'Cadastrar vaga', true)],
        doneLink: ['#jobs', 'Ver vagas'],
    },
    tailor: {
        title: 'Peça a adaptação ao Claude',
        todo: 'Na tela Vagas, escolha a vaga e o idioma do PDF e clique em Abrir no Claude. O pedido já vai escrito: é só enviar. O PDF sai na sua pasta Downloads.',
        done: ({ documents }) => `${documents.length} ${documents.length === 1 ? 'currículo adaptado' : 'currículos adaptados'}.`,
        actions: () => [link('#jobs', 'Escolher vaga', true)],
        doneLink: ['#generated', 'Ver gerados'],
    },
};

function stage(step, index, progress, refresh) {
    const config = STAGES[step.key];
    const state = step.done ? 'done' : index === progress.current ? 'now' : 'todo';
    return h('li', { class: `stage ${state}` },
        h('span', { class: 'stage-dot', 'aria-hidden': 'true' }, step.done ? '✓' : String(index + 1)),
        h('h2', {}, config.title),
        state === 'now'
            ? h('div', { class: 'stage-panel' },
                h('p', {}, config.todo),
                h('div', { class: 'actions' }, config.actions(refresh)))
            : h('p', { class: 'stage-note' },
                step.done ? config.done(progress) : 'Fica disponível depois do passo anterior.',
                step.done ? [' ', h('a', { class: 'link', href: config.doneLink[0] }, config.doneLink[1])] : null));
}

function section(title, items) {
    return items.length ? [h('h4', {}, title), ...items] : [];
}

const period = item => [item.start, item.end || 'atual'].filter(Boolean).join(' a ');

function preview(content) {
    if (!content) {
        return h('div', { class: 'doc-sheet doc-sheet-empty' },
            h('p', {}, 'O seu currículo aparece aqui, do jeito que sai no PDF, assim que você salvar.'));
    }
    const skills = Object.values(content.skills || {}).flat();
    return h('div', { class: 'doc-sheet' },
        h('h3', {}, content.name),
        content.headline ? h('p', { class: 'doc-role' }, content.headline) : null,
        h('p', { class: 'doc-contact' }, [content.contact?.email, content.contact?.phone, content.contact?.location].filter(Boolean).join('   ')),
        section('Resumo', content.summary ? [h('p', {}, content.summary)] : []),
        section('Experiência', content.experiences.slice(0, 3).map(item => h('div', {},
            h('div', { class: 'doc-job' }, `${item.title}, ${item.company}`, h('small', {}, period(item))),
            item.highlights.length ? h('ul', {}, item.highlights.slice(0, 2).map(text => h('li', {}, text))) : null))),
        section('Formação', content.education.slice(0, 2).map(item => h('p', {}, `${item.degree}, ${item.institution}`))),
        section('Habilidades', skills.length ? [h('p', {}, skills.slice(0, 14).join(', '))] : []));
}

export async function render(view, { refresh, progress }) {
    const all = progress.current === -1;
    view.replaceChildren(h('div', { class: 'start' },
        h('div', {},
            h('h1', { class: 'page-title' }, 'Seu currículo, ajustado para cada vaga'),
            h('p', { class: 'lead' }, all
                ? 'Tudo pronto. Daqui em diante, é só cadastrar vagas e pedir ao Claude para adaptar o currículo.'
                : 'Você preenche o currículo uma vez. Para cada vaga, o Claude ajusta o texto com as palavras que o recrutador procura, sem inventar nada, e o Tailored gera o PDF.'),
            h('ol', { class: 'journey' }, progress.steps.map((step, index) => stage(step, index, progress, refresh)))),
        h('aside', { class: 'preview', 'aria-label': 'Prévia do currículo base' },
            h('p', { class: 'preview-label' }, 'Seu currículo base, como sai no PDF'),
            preview(progress.resume?.content))));
}
