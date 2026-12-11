import { api } from '../api.js';
import { field, formatDateTime, h, pageHead, runAction, showFieldErrors, toast } from '../ui.js';

const lines = text => text.split('\n').map(line => line.trim()).filter(Boolean);
const orNull = text => text.trim() || null;

function input(name, value, attributes = {}) {
    return h('input', { name, value: value ?? '', autocomplete: 'off', ...attributes });
}

function textarea(name, value, rows = 3) {
    return h('textarea', { name, rows }, value ?? '');
}

function experienceBlock(experience = {}, index, onRemove) {
    const prefix = `experiences.${index}`;
    return h('fieldset', { class: 'entry', 'data-entry': 'experience' },
        h('legend', {}, `Experiência ${index + 1}`),
        h('div', { class: 'grid two' },
            field('Cargo', input(`${prefix}.title`, experience.title)),
            field('Empresa', input(`${prefix}.company`, experience.company))),
        h('div', { class: 'grid three' },
            field('Início', input(`${prefix}.start`, experience.start, { placeholder: '03/2022' })),
            field('Fim', input(`${prefix}.end`, experience.end, { placeholder: 'Vazio se for o atual' })),
            field('Local', input(`${prefix}.location`, experience.location))),
        field('Conquistas', textarea(`${prefix}.highlights`, (experience.highlights || []).join('\n'), 4),
            'Uma por linha. Comece com um verbo e traga números quando puder.'),
        h('button', { type: 'button', class: 'link danger', onclick: onRemove }, 'Remover experiência'));
}

function educationBlock(education = {}, index, onRemove) {
    const prefix = `education.${index}`;
    return h('fieldset', { class: 'entry', 'data-entry': 'education' },
        h('legend', {}, `Formação ${index + 1}`),
        h('div', { class: 'grid two' },
            field('Curso', input(`${prefix}.degree`, education.degree)),
            field('Instituição', input(`${prefix}.institution`, education.institution))),
        h('div', { class: 'grid two' },
            field('Início', input(`${prefix}.start`, education.start)),
            field('Fim', input(`${prefix}.end`, education.end))),
        h('button', { type: 'button', class: 'link danger', onclick: onRemove }, 'Remover formação'));
}

function repeatable(items, build, addLabel) {
    const list = h('div', { class: 'entries' });
    const state = [...items];
    const draw = () => list.replaceChildren(...state.map((item, index) =>
        build(item, index, () => { state.splice(index, 1); draw(); })));
    const sync = () => {
        list.querySelectorAll('fieldset').forEach((fieldset, index) => {
            const values = {};
            fieldset.querySelectorAll('[name]').forEach(control => {
                values[control.name.split('.').pop()] = control.value;
            });
            values.highlights = values.highlights !== undefined ? lines(values.highlights) : undefined;
            state[index] = values;
        });
    };
    draw();
    return {
        node: h('div', {}, list, h('button', {
            type: 'button', class: 'button small', onclick: () => { sync(); state.push({}); draw(); },
        }, addLabel)),
        read: () => { sync(); return state; },
    };
}

function readContent(form, experiences, education) {
    const value = name => form.elements[name].value;
    return {
        name: value('name').trim(),
        headline: value('headline').trim(),
        contact: {
            email: orNull(value('contact.email')),
            phone: orNull(value('contact.phone')),
            location: orNull(value('contact.location')),
            links: lines(value('contact.links')),
        },
        summary: value('summary').trim(),
        experiences: experiences.read().map(item => ({
            title: (item.title || '').trim(),
            company: (item.company || '').trim(),
            location: orNull(item.location || ''),
            start: (item.start || '').trim(),
            end: orNull(item.end || ''),
            highlights: item.highlights || [],
        })),
        education: education.read().map(item => ({
            degree: (item.degree || '').trim(),
            institution: (item.institution || '').trim(),
            start: orNull(item.start || ''),
            end: orNull(item.end || ''),
        })),
        skills: value('skills').split(',').map(skill => skill.trim()).filter(Boolean),
        languages: lines(value('languages')).map(line => {
            const [name, ...level] = line.split(/\s+-\s+/);
            return { name: name.trim(), level: (level.join(' - ') || 'Não informado').trim() };
        }),
        certifications: lines(value('certifications')),
    };
}

function sourcePanel(resume, refresh) {
    const file = h('input', { type: 'file', name: 'file', accept: 'application/pdf' });
    const upload = async () => {
        if (!file.files.length) {
            toast('Escolha o PDF do seu currículo', 'error');
            return;
        }
        const data = new FormData();
        data.append('file', file.files[0]);
        if (await runAction(() => api.post('/api/resume/source', data), 'Texto do PDF importado')) {
            refresh();
        }
    };
    return h('aside', { class: 'panel' },
        h('h2', {}, 'Importar do PDF'),
        h('p', {}, 'Envie o currículo que você já tem. O texto fica salvo, e o Claude pode transformar esse texto nos campos ao lado.'),
        file,
        h('button', { type: 'button', class: 'button', onclick: upload }, 'Importar texto do PDF'),
        resume.sourceText
            ? h('details', { class: 'source' }, h('summary', {}, 'Ver texto importado'), h('pre', {}, resume.sourceText))
            : null);
}

export async function render(view, { refresh }) {
    const resume = await api.get('/api/resume');
    const content = resume.content || { contact: {} };
    const experiences = repeatable(content.experiences || [], experienceBlock, 'Adicionar experiência');
    const education = repeatable(content.education || [], educationBlock, 'Adicionar formação');

    const form = h('form', { class: 'resume-form', novalidate: true },
        h('section', { class: 'card' },
            h('h2', {}, 'Dados pessoais'),
            h('div', { class: 'grid two' },
                field('Nome', input('name', content.name)),
                field('Título profissional', input('headline', content.headline, { placeholder: 'Desenvolvedora Backend' }))),
            h('div', { class: 'grid three' },
                field('E-mail', input('contact.email', content.contact?.email, { type: 'email' })),
                field('Telefone', input('contact.phone', content.contact?.phone)),
                field('Cidade', input('contact.location', content.contact?.location))),
            field('Links', textarea('contact.links', (content.contact?.links || []).join('\n'), 2), 'Um por linha: GitHub, LinkedIn, portfólio.')),
        h('section', { class: 'card' },
            h('h2', {}, 'Resumo'),
            field('Resumo profissional', textarea('summary', content.summary, 4))),
        h('section', { class: 'card' }, h('h2', {}, 'Experiências'), experiences.node),
        h('section', { class: 'card' }, h('h2', {}, 'Formação'), education.node),
        h('section', { class: 'card' },
            h('h2', {}, 'Habilidades e idiomas'),
            field('Habilidades', input('skills', (content.skills || []).join(', ')), 'Separadas por vírgula.'),
            h('div', { class: 'grid two' },
                field('Idiomas', textarea('languages', (content.languages || []).map(item => `${item.name} - ${item.level}`).join('\n'), 3), 'Um por linha, no formato "Inglês - Intermediário".'),
                field('Certificações', textarea('certifications', (content.certifications || []).join('\n'), 3), 'Uma por linha.'))),
        h('p', { class: 'form-error', role: 'alert' }),
        h('div', { class: 'form-footer' },
            resume.updatedAt ? h('small', {}, `Salvo em ${formatDateTime(resume.updatedAt)}`) : null,
            h('button', { type: 'submit', class: 'button primary' }, 'Salvar currículo')));

    form.addEventListener('submit', async event => {
        event.preventDefault();
        try {
            await api.put('/api/resume', readContent(form, experiences, education));
            showFieldErrors(form, null);
            toast('Currículo salvo');
            refresh();
        } catch (error) {
            showFieldErrors(form, error);
        }
    });

    view.replaceChildren(
        pageHead('Currículo base', 'É daqui que o Tailored parte para adaptar o currículo a cada vaga. Preencha com tudo o que é verdade sobre você.'),
        h('div', { class: 'resume-layout' }, form, sourcePanel(resume, refresh)));
}
