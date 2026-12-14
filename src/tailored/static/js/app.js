import { errorMessage, h } from './ui.js';
import { loadProgress } from './progress.js';
import * as connect from './pages/connect.js';
import * as generated from './pages/generated.js';
import * as jobs from './pages/jobs.js';
import * as resume from './pages/resume.js';
import * as start from './pages/start.js';

const pages = { start, resume, jobs, generated, connect };
const view = document.getElementById('view');
const seam = document.getElementById('seam');
const claudeState = document.getElementById('claude-state');

function currentPage() {
    const name = location.hash.replace(/^#/, '');
    return pages[name] ? name : 'start';
}

function renderSeam(progress) {
    seam.replaceChildren(h('ol', { class: 'seam-steps' },
        progress.steps.map((step, index) => {
            const state = step.done ? 'done' : index === progress.current ? 'now' : 'todo';
            return h('li', { class: `seam-step ${state}` },
                h('a', { href: step.href, 'aria-current': state === 'now' ? 'step' : null },
                    h('span', { class: 'seam-dot', 'aria-hidden': 'true' }, step.done ? '✓' : String(index + 1)),
                    h('span', {}, step.done ? step.doneLabel : step.todo)));
        })));
    claudeState.hidden = !progress.extension;
}

let latest = 0;

export async function refresh() {
    const name = currentPage();
    const ticket = ++latest;
    document.querySelectorAll('[data-page]').forEach(link => {
        if (link.dataset.page === name) {
            link.setAttribute('aria-current', 'page');
        } else {
            link.removeAttribute('aria-current');
        }
    });
    view.setAttribute('aria-busy', 'true');
    try {
        const progress = await loadProgress();
        if (ticket !== latest) {
            return;
        }
        renderSeam(progress);
        const page = h('div', { class: 'page' });
        await pages[name].render(page, { refresh, progress });
        if (ticket === latest) {
            view.replaceChildren(page);
        }
    } catch (error) {
        if (ticket !== latest) {
            return;
        }
        view.replaceChildren(h('section', { class: 'load-error' },
            h('h1', {}, 'Não foi possível carregar esta página'),
            h('p', {}, errorMessage(error)),
            h('button', { type: 'button', class: 'button primary', onclick: refresh }, 'Tentar de novo')));
    } finally {
        view.removeAttribute('aria-busy');
    }
}

window.addEventListener('hashchange', () => {
    refresh();
    view.focus({ preventScroll: true });
});
refresh();
