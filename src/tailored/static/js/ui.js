import { ApiError } from './api.js';

const dateTime = new Intl.DateTimeFormat('pt-BR', { day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });

const compactDateTime = new Intl.DateTimeFormat('pt-BR', { dateStyle: 'short', timeStyle: 'short' });

export const formatDateTime = iso => dateTime.format(new Date(iso));
export const formatCompactDateTime = iso => compactDateTime.format(new Date(iso));
export const LANGUAGES = { pt: 'Português', en: 'Inglês' };

export function h(tag, attributes = {}, ...children) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(attributes)) {
        if (value === null || value === undefined || value === false) {
            continue;
        }
        if (key.startsWith('on')) {
            node.addEventListener(key.slice(2).toLowerCase(), value);
        } else if (key === 'class') {
            node.className = value;
        } else if (key === 'style') {
            node.style.cssText = value;
        } else if (key === 'value') {
            node.value = value;
        } else if (value === true) {
            node.setAttribute(key, '');
        } else {
            node.setAttribute(key, value);
        }
    }
    for (const child of children.flat()) {
        if (child === null || child === undefined || child === false) {
            continue;
        }
        node.append(child instanceof Node ? child : String(child));
    }
    return node;
}

export function pageHead(title, intro, ...actions) {
    return h('header', { class: 'page-head' },
        h('div', {}, h('h1', {}, title), intro ? h('p', { class: 'lead' }, intro) : null),
        h('div', { class: 'page-actions' }, actions));
}

let toastTimer;

export function toast(message, kind = 'ok') {
    const box = document.getElementById('toast');
    box.textContent = message;
    box.className = `visible ${kind}`;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { box.className = ''; }, 3200);
}

export function errorMessage(error) {
    if (error instanceof ApiError) {
        return error.message;
    }
    return 'Não foi possível falar com o servidor. Confira se o app está rodando e tente de novo.';
}

export function fieldError(name) {
    return h('small', { class: 'field-error', 'data-error-for': name });
}

export function field(label, control, hint) {
    return h('label', { class: 'field' }, h('span', { class: 'field-label' }, label), control,
        hint ? h('small', { class: 'hint' }, hint) : null, fieldError(control.name));
}

export function showFieldErrors(form, error) {
    form.querySelectorAll('[data-error-for]').forEach(node => { node.textContent = ''; });
    const banner = form.querySelector('.form-error');
    const fieldErrors = error?.fieldErrors || {};
    let unmatched = false;
    for (const [name, message] of Object.entries(fieldErrors)) {
        const target = form.querySelector(`[data-error-for="${name}"]`);
        if (target) {
            target.textContent = message;
        } else {
            unmatched = true;
        }
    }
    if (banner) {
        banner.textContent = error && (Object.keys(fieldErrors).length === 0 || unmatched) ? errorMessage(error) : '';
    }
}

function openModal(dialog, onDone) {
    let done = false;
    const finish = () => {
        if (done) {
            return;
        }
        done = true;
        if (dialog.open) {
            dialog.close();
        }
        dialog.remove();
        onDone();
    };
    dialog.addEventListener('cancel', event => { event.preventDefault(); finish(); });
    dialog.addEventListener('close', finish);
    document.body.append(dialog);
    dialog.showModal();
    return finish;
}

export function formDialog({ title, intro, body, submitLabel, onSubmit }) {
    return new Promise(resolve => {
        const form = h('form', { class: 'dialog-form', novalidate: true },
            h('h2', {}, title),
            intro ? h('p', { class: 'dialog-intro' }, intro) : null,
            body,
            h('p', { class: 'form-error', role: 'alert' }),
            h('div', { class: 'dialog-actions' },
                h('button', { type: 'button', class: 'button quiet', onclick: () => finish() }, 'Cancelar'),
                h('button', { type: 'submit', class: 'button primary' }, submitLabel)));
        const dialog = h('dialog', { class: 'sheet' }, form);
        let result = null;
        const finish = openModal(dialog, () => resolve(result));

        form.addEventListener('submit', async event => {
            event.preventDefault();
            const submit = form.querySelector('[type="submit"]');
            submit.disabled = true;
            submit.textContent = 'Aguarde...';
            try {
                result = await onSubmit(form);
                finish();
            } catch (error) {
                showFieldErrors(form, error);
                submit.disabled = false;
                submit.textContent = submitLabel;
            }
        });
        form.querySelector('input, select, textarea')?.focus();
    });
}

export function confirmDialog({ title, message, confirmLabel }) {
    return new Promise(resolve => {
        let confirmed = false;
        let finish;
        const dialog = h('dialog', { class: 'sheet small' },
            h('h2', {}, title),
            h('p', {}, message),
            h('div', { class: 'dialog-actions' },
                h('button', { type: 'button', class: 'button quiet', onclick: () => finish() }, 'Cancelar'),
                h('button', {
                    type: 'button', class: 'button danger',
                    onclick: () => { confirmed = true; finish(); },
                }, confirmLabel)));
        finish = openModal(dialog, () => resolve(confirmed));
    });
}

export async function runAction(action, successMessage) {
    try {
        const result = await action();
        if (successMessage) {
            toast(successMessage);
        }
        return result ?? true;
    } catch (error) {
        toast(errorMessage(error), 'error');
        return undefined;
    }
}

export function emptyState(message, ...actions) {
    return h('div', { class: 'empty' }, h('p', {}, message), actions);
}

export function scoreBadge(score) {
    const level = score >= 75 ? 'high' : score >= 50 ? 'medium' : 'low';
    return h('span', { class: `score ${level}` }, `${score}%`);
}

export function termList(terms, kind) {
    return h('ul', { class: `terms ${kind}` }, terms.map(term => h('li', {}, term)));
}
