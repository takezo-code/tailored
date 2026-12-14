import { api } from '../api.js';
import { h, pageHead } from '../ui.js';

const EXTENSION_KEY = 'tailored.extensionInstalled';

const extensionInstalled = () => localStorage.getItem(EXTENSION_KEY) === 'yes';

export const markExtensionInstalled = () => localStorage.setItem(EXTENSION_KEY, 'yes');

function step({ done, title, text, actions }) {
    return h('li', { class: done ? 'card done' : 'card' },
        h('h2', {}, title, done ? h('span', { class: 'step-done' }, 'Feito') : null),
        h('p', {}, text),
        actions?.length ? h('div', { class: 'step-actions' }, actions) : null);
}

const link = (href, label, primary) => h('a', { class: primary ? 'button primary' : 'button', href }, label);

function resumeStep(resume) {
    const done = Boolean(resume?.content);
    const imported = !done && Boolean(resume?.sourceText);
    return step({
        done,
        title: 'Preencha o seu currículo',
        text: done
            ? 'Seu currículo base está salvo. Atualize sempre que tiver uma experiência nova.'
            : imported
                ? 'Você importou um PDF, mas ainda não salvou. Abra a tela Currículo, confira os campos e clique em Salvar.'
                : 'É a base de tudo. Preencha os seus dados ou importe o PDF do currículo que você já tem e confira antes de salvar.',
        actions: [link('#resume', done ? 'Ver currículo' : 'Preencher currículo', !done)],
    });
}

function connectStep(done, refresh) {
    return step({
        done,
        title: 'Conecte o Tailored ao Claude Desktop',
        text: done
            ? 'A extensão está instalada. É por ela que o Claude lê o seu currículo e gera o PDF.'
            : 'Baixe a extensão e instale no Claude Desktop em Configurações, Extensões, Configurações avançadas, Instalar extensão. Só precisa fazer uma vez.',
        actions: done
            ? [link('#connect', 'Ver instruções')]
            : [
                link('#connect', 'Ver como instalar', true),
                h('button', {
                    type: 'button', class: 'button',
                    onclick: () => {
                        markExtensionInstalled();
                        refresh();
                    },
                }, 'Já instalei'),
            ],
    });
}

function jobStep(jobs) {
    const done = jobs.length > 0;
    return step({
        done,
        title: 'Cadastre uma vaga',
        text: done
            ? `Você tem ${jobs.length} ${jobs.length === 1 ? 'vaga salva' : 'vagas salvas'}. Cada vaga tem um número, que é o que você passa ao Claude.`
            : 'Cole o texto da vaga ou envie um print na tela Vagas. Se preferir, mande a vaga direto no chat do Claude.',
        actions: [link('#jobs', done ? 'Ver vagas' : 'Cadastrar vaga', !done)],
    });
}

function tailorStep(jobs, documents) {
    const done = documents.length > 0;
    const job = jobs[0];
    const example = job
        ? `"Use o Tailored para adaptar meu currículo base para a vaga ${job.id}, em inglês."`
        : '"Use o Tailored para adaptar meu currículo base para a vaga 1, em inglês."';
    return step({
        done,
        title: 'Peça a adaptação no Claude',
        text: done
            ? 'Seus currículos adaptados ficam na tela Gerados, com a nota antes e depois. O PDF também vai para a sua pasta Downloads.'
            : `Abra uma conversa no Claude Desktop e peça: ${example} Ele confere a nota, reescreve sem inventar nada e salva o PDF na sua pasta Downloads.`,
        actions: done
            ? [link('#generated', 'Ver currículos gerados')]
            : [link('#connect', 'Montar o pedido', true)],
    });
}

export async function render(view, { refresh }) {
    const [resume, jobs, documents] = await Promise.all([
        api.get('/api/resume').catch(() => null),
        api.get('/api/job-postings').catch(() => []),
        api.get('/api/generated-resumes').catch(() => []),
    ]);

    const steps = [
        resumeStep(resume),
        connectStep(extensionInstalled() || documents.length > 0, refresh),
        jobStep(jobs),
        tailorStep(jobs, documents),
    ];
    const completed = steps.filter(item => item.classList.contains('done')).length;

    view.replaceChildren(
        pageHead('Comece aqui', completed === steps.length
            ? 'Tudo pronto. Daqui em diante, é só cadastrar vagas e pedir ao Claude para adaptar o currículo.'
            : `Quatro passos para ter o seu primeiro currículo adaptado. ${completed} de ${steps.length} feitos.`),
        h('ol', { class: 'steps' }, steps));
}
