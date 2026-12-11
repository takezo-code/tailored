import { api } from '../api.js';
import { confirmDialog, emptyState, formatCompactDateTime, h, LANGUAGES, pageHead, runAction, scoreBadge } from '../ui.js';

function row(document, refresh) {
    const improved = document.scoreAfter - document.scoreBefore;
    return h('tr', {},
        h('td', { class: 'wrap' },
            h('strong', {}, document.jobPosting.title),
            document.jobPosting.company ? h('small', { class: 'meta block' }, document.jobPosting.company) : null),
        h('td', {}, LANGUAGES[document.language]),
        h('td', {}, h('span', { class: 'scores' }, scoreBadge(document.scoreBefore), h('span', { 'aria-hidden': 'true' }, '→'), scoreBadge(document.scoreAfter)),
            improved > 0 ? h('small', { class: 'gain' }, `+${improved} pontos`) : null),
        h('td', { class: 'wrap terms-cell' }, document.missingTerms.length ? document.missingTerms.slice(0, 6).join(', ') : 'Nenhum'),
        h('td', {}, formatCompactDateTime(document.createdAt)),
        h('td', {}, h('div', { class: 'row-actions' },
            h('a', { class: 'button small primary', href: document.downloadUrl, download: document.fileName }, 'Baixar PDF'),
            h('button', {
                type: 'button', class: 'link danger',
                onclick: async () => {
                    const confirmed = await confirmDialog({
                        title: 'Excluir este currículo?', confirmLabel: 'Excluir currículo',
                        message: `${document.fileName} será apagado do histórico.`,
                    });
                    if (confirmed && await runAction(() => api.del(`/api/generated-resumes/${document.id}`), 'Currículo excluído')) {
                        refresh();
                    }
                },
            }, 'Excluir'))));
}

export async function render(view, { refresh }) {
    const documents = await api.get('/api/generated-resumes');

    view.replaceChildren(
        pageHead('Currículos gerados', 'Cada PDF guarda a nota antes e depois da adaptação e os termos da vaga que ainda não aparecem.'),
        documents.length === 0
            ? emptyState('Nenhum currículo gerado ainda. Peça ao Claude para adaptar seu currículo a uma vaga, ou gere o PDF direto na tela de Vagas.')
            : h('div', { class: 'card table-wrap' }, h('table', {},
                h('thead', {}, h('tr', {},
                    h('th', { scope: 'col' }, 'Vaga'), h('th', { scope: 'col' }, 'Idioma'), h('th', { scope: 'col' }, 'Nota'),
                    h('th', { scope: 'col' }, 'Ainda falta'), h('th', { scope: 'col' }, 'Gerado em'),
                    h('th', { scope: 'col' }, h('span', { class: 'visually-hidden' }, 'Ações')))),
                h('tbody', {}, documents.map(document => row(document, refresh))))));
}
