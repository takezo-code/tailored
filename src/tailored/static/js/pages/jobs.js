import { api } from '../api.js';
import {
    chips, claudeLink, confirmDialog, emptyState, field, formatDateTime, formDialog, h, LANGUAGES, pageHead, runAction, tailorPrompt, tape, toast,
} from '../ui.js';

let selectedId = null;
let language = 'pt';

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
        intro: 'Envie um print da vaga. O texto é lido com OCR, em português e inglês. Use um print nítido, com o texto inteiro e sem cortes: imagem tremida, pequena ou de baixa qualidade sai com palavras erradas. Se puder, prefira colar o texto da vaga.',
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
        title: 'Gerar PDF sem adaptar',
        intro: 'Gera o PDF do currículo base como ele está, sem ajustar para a vaga. Para adaptar, use Abrir no Claude.',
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

const level = score => (score >= 75 ? 'high' : score >= 50 ? 'medium' : 'low');

function jobRow(job, match, select) {
    return h('li', {},
        h('button', {
            type: 'button', class: 'job-row', 'aria-pressed': String(job.id === selectedId),
            onclick: () => select(job.id),
        },
            h('span', { class: 'job-num' }, `#${job.id}`),
            h('span', { class: 'job-name' }, h('strong', {}, job.title), job.company ? h('small', {}, job.company) : null),
            match ? h('span', { class: `score-mini ${level(match.score)}`, title: 'Nota de compatibilidade' }, String(match.score)) : null));
}

function scoreBlock(match) {
    if (!match) {
        return h('div', { class: 'block' },
            h('h3', {}, 'Quanto o seu currículo combina'),
            h('p', { class: 'muted' }, 'Salve o seu currículo na tela Currículo para ver a nota desta vaga.'));
    }
    return [
        h('div', { class: 'block' },
            h('h3', {}, 'Quanto o seu currículo combina'),
            h('div', { class: 'score-line' },
                h('span', { class: 'score-big' }, String(match.score)),
                h('p', {}, match.missingTerms.length
                    ? 'de 100. Faltam termos que a vaga pede e que o filtro do recrutador procura.'
                    : 'de 100. O seu currículo já tem todos os termos que a vaga pede.')),
            tape({ before: match.score })),
        match.matchedTerms.length || match.missingTerms.length
            ? h('div', { class: 'block' },
                h('h3', {}, 'Termos da vaga'),
                h('div', { class: 'chip-groups' }, chips(match.matchedTerms, 'hit'), chips(match.missingTerms, 'miss')),
                h('p', { class: 'hint' }, 'Verde: já está no currículo. Vermelho: falta. O Claude só usa um termo que falta se ele for verdade para você.'))
            : null,
    ];
}

function askBlock(jobs, select) {
    const job = jobs.find(item => item.id === selectedId);
    const prompt = h('p', { class: 'ask-prompt' });
    const open = h('a', { class: 'button primary' }, 'Abrir no Claude');
    const update = () => {
        const text = tailorPrompt(job, language);
        prompt.textContent = text;
        open.href = claudeLink(text);
    };
    const jobSelect = h('select', { id: 'ask-job', onchange: event => select(Number(event.target.value)) },
        jobs.map(item => h('option', { value: item.id, selected: item.id === selectedId }, `Vaga ${item.id}: ${item.title}${item.company ? ` (${item.company})` : ''}`)));
    const languages = h('div', { class: 'ask-lang', role: 'radiogroup', 'aria-labelledby': 'ask-lang-label' },
        h('span', { class: 'ask-label', id: 'ask-lang-label' }, 'Idioma do currículo gerado'),
        Object.entries({ pt: 'PDF em português', en: 'PDF em inglês' }).map(([value, label]) => h('label', {},
            h('input', {
                type: 'radio', name: 'ask-language', value, checked: value === language,
                onchange: () => { language = value; update(); },
            }), label)));
    update();
    return h('section', { class: 'ask' },
        h('h3', {}, 'Peça a adaptação ao Claude'),
        h('p', { class: 'ask-help' }, 'A adaptação acontece no Claude Desktop, com a extensão do Tailored instalada. Escolha a vaga e o idioma do PDF e clique em Abrir no Claude: a conversa abre com o pedido já escrito, é só enviar.'),
        h('div', { class: 'ask-fields' },
            h('label', { class: 'ask-field' }, h('span', { class: 'ask-label' }, 'Vaga'), jobSelect),
            languages),
        h('div', { class: 'ask-row' }, prompt, open),
        h('p', { class: 'ask-foot' }, 'O PDF adaptado vai para a sua pasta Downloads e aparece na tela Gerados.'));
}

async function detail(job, jobs, match, select, refresh) {
    const description = h('div', { class: 'description-slot' });
    return h('article', { class: 'job-detail' },
        h('header', { class: 'job-detail-head' },
            h('div', {},
                h('h2', {}, job.title),
                h('p', { class: 'muted' }, [job.company, `vaga ${job.id}`, job.source === 'IMAGE' ? 'lida de um print (confira o texto em Ver anúncio completo)' : 'colada como texto', formatDateTime(job.createdAt)].filter(Boolean).join(', '))),
            h('div', { class: 'row-actions' },
                h('button', {
                    type: 'button', class: 'button small',
                    onclick: async () => {
                        if (description.childElementCount) {
                            description.replaceChildren();
                            return;
                        }
                        const full = await runAction(() => api.get(`/api/job-postings/${job.id}`));
                        if (full) {
                            description.replaceChildren(h('pre', { class: 'description' }, full.description));
                        }
                    },
                }, 'Ver anúncio completo'))),
        description,
        scoreBlock(match),
        askBlock(jobs, select),
        h('footer', { class: 'job-detail-foot' },
            h('button', {
                type: 'button', class: 'link',
                onclick: async () => {
                    if (await openGenerateDialog(job)) {
                        toast('PDF gerado. Ele está em Gerados');
                        refresh();
                    }
                },
            }, 'Gerar PDF sem adaptar'),
            h('button', {
                type: 'button', class: 'link danger',
                onclick: async () => {
                    const confirmed = await confirmDialog({
                        title: `Excluir ${job.title}?`, confirmLabel: 'Excluir vaga',
                        message: 'Vagas que já têm currículos gerados só podem ser excluídas depois desses currículos.',
                    });
                    if (confirmed && await runAction(() => api.del(`/api/job-postings/${job.id}`), 'Vaga excluída')) {
                        selectedId = null;
                        refresh();
                    }
                },
            }, 'Excluir vaga')));
}

export async function render(view, { refresh, progress }) {
    const { jobs } = progress;
    const after = async action => {
        const saved = await action();
        if (saved) {
            selectedId = saved.id ?? selectedId;
            toast('Vaga salva');
            refresh();
        }
    };
    const head = pageHead('Vagas', 'Escolha uma vaga para ver quanto o seu currículo combina e pedir a adaptação ao Claude.',
        h('button', { type: 'button', class: 'button', onclick: () => after(openImageDialog) }, 'Enviar print'),
        h('button', { type: 'button', class: 'button primary', onclick: () => after(openTextDialog) }, 'Colar texto'));

    if (jobs.length === 0) {
        view.replaceChildren(head, emptyState('Nenhuma vaga ainda. Cole o texto de uma vaga ou envie um print dela. Se preferir, mande a vaga direto no chat do Claude.'));
        return;
    }
    if (!jobs.some(job => job.id === selectedId)) {
        selectedId = jobs[0].id;
    }
    const hasResume = Boolean(progress.resume?.content);
    const matches = new Map(await Promise.all(jobs.map(async job => [
        job.id, hasResume ? await api.get(`/api/job-postings/${job.id}/match`).catch(() => null) : null,
    ])));

    const list = h('ul', { class: 'job-index-list' });
    const search = h('input', { type: 'search', placeholder: 'Buscar vaga ou empresa', 'aria-label': 'Buscar vaga' });
    const detailSlot = h('div');
    const select = async id => {
        selectedId = id;
        drawList();
        const job = jobs.find(item => item.id === id);
        detailSlot.replaceChildren(await detail(job, jobs, matches.get(id), select, refresh));
    };
    const drawList = () => {
        const term = search.value.trim().toLowerCase();
        const visible = jobs.filter(job => !term || `${job.title} ${job.company ?? ''}`.toLowerCase().includes(term));
        list.replaceChildren(...visible.map(job => jobRow(job, matches.get(job.id), select)));
    };
    search.addEventListener('input', drawList);

    view.replaceChildren(head, h('div', { class: 'jobs-layout' },
        h('div', { class: 'job-index' }, h('div', { class: 'job-index-head' }, search), list),
        detailSlot));
    await select(selectedId);
}
