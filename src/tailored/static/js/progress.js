import { api } from './api.js';

const EXTENSION_KEY = 'tailored.extensionInstalled';

export const markExtensionInstalled = () => localStorage.setItem(EXTENSION_KEY, 'yes');

export async function loadProgress() {
    const [resume, jobs, documents] = await Promise.all([
        api.get('/api/resume').catch(() => null),
        api.get('/api/job-postings').catch(() => []),
        api.get('/api/generated-resumes').catch(() => []),
    ]);
    const extension = localStorage.getItem(EXTENSION_KEY) === 'yes' || documents.length > 0;
    const steps = [
        { key: 'resume', done: Boolean(resume?.content), todo: 'Preencher o currículo', doneLabel: 'Currículo salvo', href: '#resume' },
        { key: 'connect', done: extension, todo: 'Conectar ao Claude', doneLabel: 'Claude conectado', href: '#connect' },
        { key: 'job', done: jobs.length > 0, todo: 'Cadastrar uma vaga', doneLabel: 'Vaga cadastrada', href: '#jobs' },
        { key: 'tailor', done: documents.length > 0, todo: 'Pedir a adaptação', doneLabel: 'Currículo adaptado', href: '#jobs' },
    ];
    return { resume, jobs, documents, extension, steps, current: steps.findIndex(step => !step.done) };
}
