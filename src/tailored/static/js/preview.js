import { h } from './ui.js';

const LEVELS = { native: 'Nativo' };

const period = item => [item.start, item.end || (item.start ? 'atual' : null)].filter(Boolean).join(' a ');

function section(title, items) {
    return items.length ? [h('h4', {}, title), ...items] : [];
}

function bullets(lines) {
    const filled = (lines || []).filter(line => line.trim());
    return filled.length ? h('ul', {}, filled.map(text => h('li', {}, text))) : null;
}

export function resumePreview(content, emptyText) {
    const hasName = Boolean(content?.name?.trim());
    if (!content || (!hasName && !content.summary && !content.experiences?.length)) {
        return h('div', { class: 'doc-sheet doc-sheet-empty' }, h('p', {}, emptyText));
    }
    const skills = Object.values(content.skills || {}).flat();
    const contact = [content.contact?.email, content.contact?.phone, content.contact?.location,
        ...(content.contact?.links || []).map(link => link.url)].filter(Boolean);
    return h('div', { class: 'doc-sheet' },
        h('h3', {}, hasName ? content.name : 'Seu nome'),
        content.headline ? h('p', { class: 'doc-role' }, content.headline) : null,
        contact.length ? h('p', { class: 'doc-contact' }, contact.join('   ')) : null,
        section('Resumo', content.summary ? [h('p', {}, content.summary)] : []),
        section('Experiência', (content.experiences || []).map(item => h('div', { class: 'doc-item' },
            h('div', { class: 'doc-job' }, [item.title, item.company].filter(Boolean).join(', '), h('small', {}, period(item))),
            bullets(item.highlights)))),
        section('Projetos', (content.projects || []).map(item => h('div', { class: 'doc-item' },
            h('div', { class: 'doc-job' }, item.name, h('small', {}, (item.technologies || []).join(', '))),
            bullets(item.highlights)))),
        section('Formação', (content.education || []).map(item => h('div', { class: 'doc-job' },
            [item.degree, item.institution].filter(Boolean).join(', '), h('small', {}, period(item))))),
        section('Habilidades', skills.length ? [h('p', {}, skills.join(', '))] : []),
        section('Idiomas', (content.languages || []).length
            ? [h('p', {}, content.languages.map(item => `${item.name} (${LEVELS[item.level] ?? item.level})`).join(', '))]
            : []),
        section('Certificações', (content.certifications || []).map(item => h('p', {}, [item.name, item.issuer, item.date].filter(Boolean).join(', ')))));
}
