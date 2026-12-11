import { errorMessage, h } from './ui.js';
import * as connect from './pages/connect.js';
import * as generated from './pages/generated.js';
import * as jobs from './pages/jobs.js';
import * as resume from './pages/resume.js';

const pages = { resume, jobs, generated, connect };
const view = document.getElementById('view');

function currentPage() {
    const name = location.hash.replace(/^#/, '');
    return pages[name] ? name : 'resume';
}

export async function refresh() {
    const name = currentPage();
    document.querySelectorAll('[data-page]').forEach(link => {
        if (link.dataset.page === name) {
            link.setAttribute('aria-current', 'page');
        } else {
            link.removeAttribute('aria-current');
        }
    });
    view.setAttribute('aria-busy', 'true');
    try {
        await pages[name].render(view, { refresh });
    } catch (error) {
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
