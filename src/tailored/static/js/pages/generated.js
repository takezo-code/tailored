import { api } from '../api.js';
import { chips, confirmDialog, emptyState, formatCompactDateTime, h, LANGUAGES, pageHead, runAction, tape } from '../ui.js';

function thumb() {
    return h('div', { class: 'gen-thumb', 'aria-hidden': 'true' },
        ['title', '', 'accent', '', '', '', 'accent', '', ''].map(kind => h('i', { class: kind || null })));
}

function row(document, refresh) {
    return h('li', { class: 'gen' },
        thumb(),
        h('div', {},
            h('h2', {}, document.jobPosting.title),
            h('p', { class: 'muted' }, [document.jobPosting.company, formatCompactDateTime(document.createdAt)].filter(Boolean).join(', ')),
            h('span', { class: 'lang' }, LANGUAGES[document.language])),
        h('div', {},
            tape({ before: document.scoreBefore, after: document.scoreAfter }),
            document.missingTerms.length
                ? h('div', { class: 'gen-missing' }, h('span', {}, 'Ainda faltam:'), chips(document.missingTerms.slice(0, 6), 'miss'))
                : h('p', { class: 'gen-missing muted' }, 'Nenhum termo da vaga ficou de fora.')),
        h('div', { class: 'gen-actions' },
            h('a', { class: 'button primary small', href: document.downloadUrl, download: document.fileName }, 'Baixar PDF'),
            h('button', {
                type: 'button', class: 'link danger',
                onclick: async () => {
                    const confirmed = await confirmDialog({
                        title: 'Excluir este currículo?', confirmLabel: 'Excluir currículo',
                        message: `${document.fileName} será apagado do histórico. A cópia na pasta Downloads continua lá.`,
                    });
                    if (confirmed && await runAction(() => api.del(`/api/generated-resumes/${document.id}`), 'Currículo excluído')) {
                        refresh();
                    }
                },
            }, 'Excluir')));
}

export async function render(view, { refresh, progress }) {
    const { documents } = progress;
    view.replaceChildren(
        pageHead('Currículos gerados', 'Cada PDF fica salvo aqui e na sua pasta Downloads, com a nota antes e depois do ajuste.'),
        documents.length === 0
            ? emptyState('Nenhum currículo gerado ainda. Na tela Vagas, escolha uma vaga e clique em Abrir no Claude para pedir a adaptação.')
            : h('ol', { class: 'gen-list' }, documents.map(document => row(document, refresh))));
}
