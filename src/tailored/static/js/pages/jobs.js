import { api } from '../api.js';
import {
    confirmDialog, emptyState, field, formatDateTime, formDialog, h, LANGUAGES, pageHead, runAction, scoreBadge, termList, toast,
} from '../ui.js';

function titleFields() {
    return h('div', { class: 'grid two' },
        field('Título da vaga', h('input', { name: 'title', autocomplete: 'off' })),
        field('Empresa (opcional)', h('input', { name: 'company', autocomplete: 'off' })));
}

function openTextDialog() {
    return formDialog({
        title: 'Nova vaga pelo texto',
        intro: 'Cole a descrição completa da vaga, com requisitos e diferenciais.',
        submitLabel: 'Salvar vaga',
        body: [titleFields(), field('Descrição', h('textarea', { name: 'description', rows: 10 }))],
        onSubmit: form => api.post('/api/job-postings', {
            title: form.elements.title.value,
            company: form.elements.company.value || null,
            description: form.elements.description.value,
        }),
    });
}

function openImageDialog() {
    return formDialog({
        title: 'Nova vaga pelo print',
        intro: 'Envie um print da vaga. O texto é lido com OCR, em português e inglês.',
        submitLabel: 'Ler e salvar vaga',
        body: [titleFields(), field('Print da vaga', h('input', { name: 'file', type: 'file', accept: 'image/png,image/jpeg,image/webp' }))],
        onSubmit: form => {
            const data = new FormData(form);
            if (!data.get('company')) {
                data.delete('company');
            }
            return api.post('/api/job-postings/image', data);
        },
    });
}

function openGenerateDialog(job) {
    return formDialog({
        title: 'Gerar PDF para esta vaga',
        intro: 'Gera o PDF do currículo base, sem adaptação. Para adaptar com IA, peça ao Claude pelo conector do Tailored.',
        submitLabel: 'Gerar PDF',
        body: h('fieldset', { class: 'choice' },
            h('legend', {}, 'Idioma do currículo'),
            Object.entries(LANGUAGES).map(([value, label], index) => h('label', { class: 'option' },
                h('input', { type: 'radio', name: 'language', value, checked: index === 0 }), label))),
        onSubmit: form => api.post('/api/generated-resumes', {
            jobPostingId: job.id, language: form.elements.language.value,
        }),
    });
}

async function showMatch(job, slot) {
    const match = await runAction(() => api.get(`/api/job-postings/${job.id}/match`));
    if (!match) {
        return;
    }
    slot.replaceChildren(
        h('div', { class: 'match-head' }, scoreBadge(match.score), h('span', {}, 'de compatibilidade com o currículo base')),
        match.matchedTerms.length ? h('div', {}, h('h4', {}, 'Já aparece no currículo'), termList(match.matchedTerms, 'matched')) : null,
        match.missingTerms.length ? h('div', {}, h('h4', {}, 'Ainda falta'), termList(match.missingTerms, 'missing')) : null);
}

async function showDescription(job, slot) {
    const full = await runAction(() => api.get(`/api/job-postings/${job.id}`));
    if (full) {
        slot.replaceChildren(h('pre', { class: 'description' }, full.description));
    }
}

function jobCard(job, refresh) {
    const slot = h('div', { class: 'job-slot' });
    return h('li', { class: 'card job' },
        h('div', { class: 'job-head' },
            h('div', {},
                h('h2', {}, job.title),
                h('p', { class: 'meta' }, [job.company, job.source === 'IMAGE' ? 'Lida de um print' : 'Colada como texto', formatDateTime(job.createdAt)].filter(Boolean).join(' | '))),
            h('span', { class: 'job-id' }, `Vaga ${job.id}`)),
        h('div', { class: 'actions' },
            h('button', { type: 'button', class: 'button primary small', onclick: () => showMatch(job, slot) }, 'Ver compatibilidade'),
            h('button', {
                type: 'button', class: 'button small',
                onclick: async () => {
                    if (await openGenerateDialog(job)) {
                        toast('PDF gerado. Ele está em Gerados');
                    }
                },
            }, 'Gerar PDF'),
            h('button', { type: 'button', class: 'link', onclick: () => showDescription(job, slot) }, 'Ver descrição'),
            h('button', {
                type: 'button', class: 'link danger',
                onclick: async () => {
                    const confirmed = await confirmDialog({
                        title: `Excluir ${job.title}?`, confirmLabel: 'Excluir vaga',
                        message: 'Vagas que já têm currículos gerados só podem ser excluídas depois desses currículos.',
                    });
                    if (confirmed && await runAction(() => api.del(`/api/job-postings/${job.id}`), 'Vaga excluída')) {
                        refresh();
                    }
                },
            }, 'Excluir')),
        slot);
}

export async function render(view, { refresh }) {
    const jobs = await api.get('/api/job-postings');
    const after = async action => { if (await action()) { toast('Vaga salva'); refresh(); } };

    view.replaceChildren(
        pageHead('Vagas', 'Guarde as vagas que te interessam. O Claude usa o número da vaga para adaptar o currículo.',
            h('button', { type: 'button', class: 'button', onclick: () => after(openImageDialog) }, 'Enviar print'),
            h('button', { type: 'button', class: 'button primary', onclick: () => after(openTextDialog) }, 'Colar texto')),
        jobs.length === 0
            ? emptyState('Nenhuma vaga ainda. Cole o texto de uma vaga ou envie um print dela.')
            : h('ul', { class: 'job-list' }, jobs.map(job => jobCard(job, refresh))));
}
