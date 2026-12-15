import { api } from '../api.js';
import { resumePreview } from '../preview.js';
import { confirmDialog, errorMessage, field, formatDateTime, h, pageHead, showFieldErrors, toast } from '../ui.js';

const LINK_KINDS = [
    { kind: 'github', label: 'GitHub', placeholder: 'github.com/seu-usuario' },
    { kind: 'linkedin', label: 'LinkedIn', placeholder: 'linkedin.com/in/seu-usuario' },
    { kind: 'portfolio', label: 'Portfólio', placeholder: 'seu-portfolio.dev' },
    { kind: 'gitlab', label: 'GitLab', placeholder: 'gitlab.com/seu-usuario' },
    { kind: 'website', label: 'Site ou blog', placeholder: 'seublog.dev' },
    { kind: 'other', label: 'Outro link', placeholder: 'https://' },
];

const LANGUAGE_LEVELS = [
    ['native', 'Nativo'],
    ['C2', 'C2 - Proficiente'],
    ['C1', 'C1 - Avançado'],
    ['B2', 'B2 - Intermediário superior'],
    ['B1', 'B1 - Intermediário'],
    ['A2', 'A2 - Básico'],
    ['A1', 'A1 - Iniciante'],
];

const LANGUAGE_NAMES = ['Português', 'Inglês', 'Espanhol', 'Francês', 'Alemão', 'Italiano', 'Japonês', 'Mandarim', 'Coreano', 'Libras'];

const SECTIONS = {
    experiences: {
        legend: 'Experiência',
        add: 'Adicionar experiência',
        remove: 'Remover experiência',
        rows: [
            [{ key: 'title', label: 'Cargo' }, { key: 'company', label: 'Empresa' }],
            [
                { key: 'start', label: 'Início', placeholder: '03/2022' },
                { key: 'end', label: 'Fim', placeholder: 'Vazio se for o atual', optional: true },
                { key: 'location', label: 'Local', optional: true },
            ],
            [{
                key: 'highlights', label: 'Conquistas', type: 'lines', rows: 4,
                hint: 'Uma por linha. Comece com um verbo e traga números quando puder.',
            }],
        ],
    },
    projects: {
        legend: 'Projeto',
        add: 'Adicionar projeto',
        remove: 'Remover projeto',
        rows: [
            [{ key: 'name', label: 'Nome do projeto' }, { key: 'url', label: 'Link', placeholder: 'github.com/voce/projeto', optional: true }],
            [{ key: 'technologies', label: 'Tecnologias', type: 'list', placeholder: 'Python, FastAPI, PostgreSQL', hint: 'Separadas por vírgula.' }],
            [{
                key: 'highlights', label: 'O que o projeto faz e o que você fez', type: 'lines', rows: 3,
                hint: 'Uma linha por destaque.',
            }],
        ],
    },
    certifications: {
        legend: 'Certificação',
        add: 'Adicionar certificação',
        remove: 'Remover certificação',
        rows: [
            [{ key: 'name', label: 'Certificação', placeholder: 'AWS Certified Cloud Practitioner' }, { key: 'issuer', label: 'Emitida por', optional: true }],
            [{ key: 'date', label: 'Data', placeholder: '2024', optional: true }, { key: 'url', label: 'Link de validação', optional: true }],
        ],
    },
    championships: {
        legend: 'Campeonato',
        add: 'Adicionar campeonato',
        remove: 'Remover campeonato',
        rows: [
            [{ key: 'name', label: 'Campeonato ou competição', placeholder: 'Hackathon, maratona de programação' }, { key: 'organizer', label: 'Organizador', optional: true }],
            [{ key: 'date', label: 'Data', optional: true }, { key: 'result', label: 'Resultado', placeholder: '1º lugar, finalista', optional: true }],
            [{ key: 'highlights', label: 'O que você fez', type: 'lines', rows: 3, hint: 'Uma linha por destaque.' }],
        ],
    },
    languages: {
        legend: 'Idioma',
        add: 'Adicionar idioma',
        remove: 'Remover idioma',
        rows: [[
            { key: 'name', label: 'Idioma', placeholder: 'Inglês', list: 'language-names' },
            { key: 'level', label: 'Nível', type: 'select', options: LANGUAGE_LEVELS },
        ]],
    },
    education: {
        legend: 'Formação',
        add: 'Adicionar formação',
        remove: 'Remover formação',
        rows: [
            [{ key: 'degree', label: 'Curso' }, { key: 'institution', label: 'Instituição' }],
            [{ key: 'start', label: 'Início', optional: true }, { key: 'end', label: 'Fim', optional: true }],
        ],
    },
};

const lines = text => text.split('\n').map(line => line.trim()).filter(Boolean);
const commaList = text => text.split(',').map(item => item.trim()).filter(Boolean);

function renderControl(spec, name, value) {
    if (spec.type === 'lines') {
        return h('textarea', { name, rows: spec.rows || 3, placeholder: spec.placeholder }, (value || []).join('\n'));
    }
    if (spec.type === 'textarea') {
        return h('textarea', { name, rows: spec.rows || 3, placeholder: spec.placeholder }, value ?? '');
    }
    if (spec.type === 'select') {
        return h('select', { name }, spec.options.map(([optionValue, label]) =>
            h('option', { value: optionValue, selected: optionValue === value }, label)));
    }
    const text = spec.type === 'list' ? (value || []).join(', ') : value ?? '';
    return h('input', { name, value: text, placeholder: spec.placeholder, autocomplete: 'off', list: spec.list });
}

function readControl(spec, raw) {
    if (spec.type === 'lines') {
        return lines(raw);
    }
    if (spec.type === 'list') {
        return commaList(raw);
    }
    const text = raw.trim();
    return spec.optional ? text || null : text;
}

function grid(cells) {
    if (cells.length === 1) {
        return cells[0];
    }
    return h('div', { class: `grid ${cells.length === 2 ? 'two' : 'three'}` }, cells);
}

function repeatable(sectionKey, items) {
    const section = SECTIONS[sectionKey];
    const fields = section.rows.flat();
    const list = h('div', { class: 'entries' });
    const state = items.map(item => ({ ...item }));

    const sync = () => {
        list.querySelectorAll('fieldset').forEach((fieldset, index) => {
            for (const spec of fields) {
                const control = fieldset.querySelector(`[name="${sectionKey}.${index}.${spec.key}"]`);
                state[index][spec.key] = readControl(spec, control.value);
            }
        });
    };

    const draw = () => list.replaceChildren(...state.map((item, index) => h('fieldset', { class: 'entry' },
        h('legend', {}, `${section.legend} ${index + 1}`),
        section.rows.map(row => grid(row.map(spec =>
            field(spec.label, renderControl(spec, `${sectionKey}.${index}.${spec.key}`, item[spec.key]), spec.hint)))),
        h('button', {
            type: 'button', class: 'link danger',
            onclick: () => { sync(); state.splice(index, 1); draw(); },
        }, section.remove))));

    draw();
    return {
        node: h('div', {}, list, h('button', {
            type: 'button', class: 'button small',
            onclick: () => { sync(); state.push({}); draw(); list.lastElementChild?.querySelector('input, textarea')?.focus(); },
        }, section.add)),
        read: () => {
            sync();
            return state.map(item => Object.fromEntries(fields.map(spec =>
                [spec.key, item[spec.key] ?? readControl(spec, '')])));
        },
    };
}

function linkEditor(links) {
    const state = links.map(link => ({ ...link }));
    const list = h('div', { class: 'link-list' });
    const kindOf = kind => LINK_KINDS.find(item => item.kind === kind) || LINK_KINDS.at(-1);

    const sync = () => {
        list.querySelectorAll('input').forEach((input, index) => { state[index].url = input.value.trim(); });
    };

    const draw = () => list.replaceChildren(...state.map((link, index) => h('div', { class: 'link-row' },
        h('span', { class: 'link-kind' }, kindOf(link.kind).label),
        h('div', { class: 'link-input' },
            h('input', {
                name: `contact.links.${index}.url`, value: link.url, autocomplete: 'off',
                placeholder: kindOf(link.kind).placeholder, 'aria-label': `Endereço do ${kindOf(link.kind).label}`,
            }),
            h('small', { class: 'field-error', 'data-error-for': `contact.links.${index}.url` })),
        h('button', {
            type: 'button', class: 'link danger', 'aria-label': `Remover ${kindOf(link.kind).label}`,
            onclick: () => { sync(); state.splice(index, 1); draw(); },
        }, 'Remover'))));

    const add = kind => {
        sync();
        state.push({ kind, url: '' });
        draw();
        list.lastElementChild.querySelector('input').focus();
    };

    draw();
    return {
        node: h('div', { class: 'field' },
            h('span', { class: 'field-label' }, 'Links'),
            list,
            h('div', { class: 'chip-row' }, LINK_KINDS.map(item =>
                h('button', { type: 'button', class: 'chip add', onclick: () => add(item.kind) }, `+ ${item.label}`)))),
        read: () => { sync(); return state.map(({ kind, url }) => ({ kind, url })); },
    };
}

function skillsEditor(skills, categories) {
    const state = Object.fromEntries(categories.map(category => [category.key, [...(skills[category.key] || [])]]));
    const same = (a, b) => a.toLowerCase() === b.toLowerCase();

    const group = category => {
        const chips = h('div', { class: 'chip-row' });
        const custom = h('input', {
            autocomplete: 'off', placeholder: 'Outra? Digite e aperte Enter',
            'aria-label': `Adicionar outra opção em ${category.label}`,
        });
        const selected = () => state[category.key];
        const draw = () => {
            const extras = selected().filter(item => !category.options.some(option => same(option, item)));
            chips.replaceChildren(...[...category.options, ...extras].map(option => {
                const pressed = selected().some(item => same(item, option));
                return h('button', {
                    type: 'button', class: 'chip', 'aria-pressed': String(pressed),
                    onclick: () => {
                        state[category.key] = pressed
                            ? selected().filter(item => !same(item, option))
                            : [...selected(), option];
                        draw();
                    },
                }, option);
            }));
        };
        const addCustom = () => {
            const value = custom.value.trim();
            if (value && !selected().some(item => same(item, value))) {
                state[category.key] = [...selected(), value];
                draw();
            }
            custom.value = '';
        };
        custom.addEventListener('keydown', event => {
            if (event.key === 'Enter') {
                event.preventDefault();
                addCustom();
            }
        });
        draw();
        return h('div', { class: 'skill-group' },
            h('h3', {}, category.label),
            chips,
            h('div', { class: 'custom-skill' },
                custom,
                h('button', { type: 'button', class: 'button small', onclick: addCustom }, 'Adicionar')),
            h('small', { class: 'field-error', 'data-error-for': `skills.${category.key}` }));
    };

    return {
        node: h('div', { class: 'skill-groups' }, categories.map(group)),
        read: () => ({ ...state }),
    };
}

function readContent(form, editors) {
    const value = name => form.elements[name].value;
    const orNull = name => value(name).trim() || null;
    return {
        name: value('name').trim(),
        headline: value('headline').trim(),
        contact: {
            email: orNull('contact.email'),
            phone: orNull('contact.phone'),
            location: orNull('contact.location'),
            links: editors.links.read(),
        },
        summary: value('summary').trim(),
        experiences: editors.experiences.read(),
        education: editors.education.read(),
        skills: editors.skills.read(),
        languages: editors.languages.read(),
        projects: editors.projects.read(),
        certifications: editors.certifications.read(),
        championships: editors.championships.read(),
    };
}

function sourcePanel(resume, hasContent, onImported) {
    const file = h('input', { type: 'file', name: 'file', accept: 'application/pdf' });
    const button = h('button', { type: 'button', class: 'button primary' }, 'Importar e preencher');
    button.addEventListener('click', async () => {
        if (!file.files.length) {
            toast('Escolha o PDF do seu currículo', 'error');
            return;
        }
        if (hasContent && !await confirmDialog({
            title: 'Substituir o que está no formulário?',
            message: 'Os campos vão ser preenchidos com o que o Tailored encontrar no PDF. Nada é salvo até você clicar em Salvar currículo.',
            confirmLabel: 'Substituir campos',
        })) {
            return;
        }
        const data = new FormData();
        data.append('file', file.files[0]);
        button.disabled = true;
        button.textContent = 'Lendo o PDF...';
        try {
            onImported(await api.post('/api/resume/import', data));
        } catch (error) {
            toast(errorMessage(error), 'error');
            button.disabled = false;
            button.textContent = 'Importar e preencher';
        }
    });
    return h('aside', { class: 'panel' },
        h('h2', {}, 'Importar do PDF'),
        h('p', {}, 'Envie o currículo que você já tem. O Tailored lê o PDF e preenche os campos ao lado para você conferir antes de salvar.'),
        file,
        button,
        resume.sourceText
            ? h('details', { class: 'source' }, h('summary', {}, 'Ver texto importado'), h('pre', {}, resume.sourceText))
            : null);
}

function importBanner(imported) {
    if (!imported) {
        return null;
    }
    const found = imported.filled.length
        ? `Preenchido a partir do PDF: ${imported.filled.join(', ')}.`
        : 'Não reconheci as seções deste PDF. O texto ficou salvo; preencha os campos ou peça ao Claude para montar o currículo a partir dele.';
    return h('div', { class: 'import-banner', role: 'status' },
        h('strong', {}, found),
        h('span', {}, ' Confira cada campo, ajuste o que vier errado e clique em Salvar currículo. Nada foi salvo ainda.'));
}

export async function render(view, { refresh }) {
    const [resume, catalog] = await Promise.all([api.get('/api/resume'), api.get('/api/resume/catalog')]);
    show(view, { resume, catalog, refresh, imported: null });
}

function show(view, { resume, catalog, refresh, imported }) {
    const content = imported?.draft || resume.content || { contact: {} };
    const editors = {
        links: linkEditor(content.contact?.links || []),
        experiences: repeatable('experiences', content.experiences || []),
        education: repeatable('education', content.education || []),
        skills: skillsEditor(content.skills || {}, catalog.skillCategories),
        languages: repeatable('languages', content.languages || []),
        projects: repeatable('projects', content.projects || []),
        certifications: repeatable('certifications', content.certifications || []),
        championships: repeatable('championships', content.championships || []),
    };
    const input = (name, value, attributes = {}) => h('input', { name, value: value ?? '', autocomplete: 'off', ...attributes });
    const textarea = (name, value, rows) => h('textarea', { name, rows }, value ?? '');

    const form = h('form', { class: 'resume-form', novalidate: true },
        importBanner(imported),
        h('section', { class: 'card' },
            h('h2', {}, 'Dados pessoais'),
            h('div', { class: 'grid two' },
                field('Nome', input('name', content.name)),
                field('Título profissional', input('headline', content.headline, { placeholder: 'Desenvolvedora Backend' }))),
            h('div', { class: 'grid three' },
                field('E-mail', input('contact.email', content.contact?.email, { type: 'email' })),
                field('Telefone', input('contact.phone', content.contact?.phone)),
                field('Cidade', input('contact.location', content.contact?.location))),
            editors.links.node),
        h('section', { class: 'card' },
            h('h2', {}, 'Resumo'),
            field('Resumo profissional', textarea('summary', content.summary, 4))),
        h('section', { class: 'card' }, h('h2', {}, 'Experiências'), editors.experiences.node),
        h('section', { class: 'card' },
            h('h2', {}, 'Projetos'),
            h('p', { class: 'card-intro' }, 'Projetos pessoais, de faculdade ou open source. Para quem está começando, é aqui que o currículo ganha força.'),
            editors.projects.node),
        h('section', { class: 'card' }, h('h2', {}, 'Formação'), editors.education.node),
        h('section', { class: 'card' }, h('h2', {}, 'Certificações'), editors.certifications.node),
        h('section', { class: 'card' },
            h('h2', {}, 'Campeonatos'),
            h('p', { class: 'card-intro' }, 'Hackathons, maratonas de programação, CTFs e outras competições.'),
            editors.championships.node),
        h('section', { class: 'card' },
            h('h2', {}, 'Habilidades'),
            h('p', { class: 'card-intro' }, 'Clique no que você usa. Se faltar algo, digite no campo da categoria.'),
            editors.skills.node),
        h('section', { class: 'card' },
            h('h2', {}, 'Idiomas'),
            h('p', { class: 'card-intro' }, 'Use a escala do Quadro Europeu (CEFR), a mesma que as vagas costumam pedir: B2 para conversar no trabalho, C1 para reuniões e entrevistas sem esforço.'),
            editors.languages.node,
            h('datalist', { id: 'language-names' }, LANGUAGE_NAMES.map(name => h('option', { value: name })))),
        h('p', { class: 'form-error', role: 'alert' }),
        h('div', { class: 'form-footer' },
            !imported && resume.updatedAt ? h('small', {}, `Salvo em ${formatDateTime(resume.updatedAt)}`) : null,
            h('button', { type: 'submit', class: 'button primary' }, 'Salvar currículo')));

    form.addEventListener('submit', async event => {
        event.preventDefault();
        try {
            await api.put('/api/resume', readContent(form, editors));
            showFieldErrors(form, null);
            toast('Currículo salvo');
            refresh();
        } catch (error) {
            showFieldErrors(form, error);
        }
    });

    const preview = h('div', { class: 'live-preview' });
    let pending = false;
    const updatePreview = () => {
        if (pending) {
            return;
        }
        pending = true;
        requestAnimationFrame(() => {
            pending = false;
            let current;
            try {
                current = readContent(form, editors);
            } catch {
                return;
            }
            preview.replaceChildren(resumePreview(current, 'Comece a preencher e o seu currículo aparece aqui, do jeito que sai no PDF.'));
        });
    };
    for (const type of ['input', 'change', 'click']) {
        form.addEventListener(type, updatePreview);
    }

    view.replaceChildren(
        pageHead('Currículo base', 'É daqui que o Tailored parte para adaptar o currículo a cada vaga. Preencha com tudo o que é verdade sobre você.'),
        h('div', { class: 'resume-layout' }, form,
            h('aside', { class: 'resume-side' },
                sourcePanel(resume, Boolean(resume.content || imported), result => {
                    show(view, { resume: { ...resume, sourceText: result.sourceText }, catalog, refresh, imported: result });
                    view.querySelector('.import-banner')?.scrollIntoView({ block: 'start' });
                }),
                h('div', { class: 'preview-head' },
                    h('p', { class: 'preview-label' }, 'Prévia, atualiza enquanto você digita'),
                    resume.content && !imported
                        ? h('span', { class: 'preview-download' }, 'Baixar PDF:',
                            h('a', { class: 'link', href: '/api/resume/pdf?language=pt', download: '' }, 'português'),
                            h('a', { class: 'link', href: '/api/resume/pdf?language=en', download: '' }, 'inglês'))
                        : null),
                resume.content && !imported
                    ? h('p', { class: 'preview-note' }, 'O PDF baixado é o currículo salvo. Se você mudou algo, salve antes de baixar.')
                    : null,
                preview)));
    updatePreview();
}
