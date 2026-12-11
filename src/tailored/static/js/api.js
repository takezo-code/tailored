export class ApiError extends Error {
    constructor(status, problem) {
        super(problem?.detail || `A requisição falhou com status ${status}`);
        this.status = status;
        this.fieldErrors = problem?.errors || {};
    }
}

async function request(method, path, body) {
    const options = { method, headers: { Accept: 'application/json' } };
    if (body instanceof FormData) {
        options.body = body;
    } else if (body !== undefined) {
        options.headers['Content-Type'] = 'application/json';
        options.body = JSON.stringify(body);
    }
    const response = await fetch(path, options);
    if (response.status === 204) {
        return null;
    }
    const data = await response.json().catch(() => null);
    if (!response.ok) {
        throw new ApiError(response.status, data);
    }
    return data;
}

export const api = {
    get: path => request('GET', path),
    post: (path, body) => request('POST', path, body),
    put: (path, body) => request('PUT', path, body),
    del: path => request('DELETE', path),
};
