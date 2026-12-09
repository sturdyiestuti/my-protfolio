/**
 * @typedef {import('./api-types').Project} Project
 * @typedef {import('./api-types').ContactSubmission} ContactSubmission
 * @typedef {import('./api-types').ContactSubmissionResult} ContactSubmissionResult
 * @typedef {import('./api-types').PortfolioApiError} PortfolioApiError
 */

const API_BASE_URL = (
  import.meta.env.PUBLIC_API_BASE_URL || 'http://127.0.0.1:8000/api'
).replace(/\/$/, '');

/** @param {string} path @param {RequestInit} [options] */
async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: { Accept: 'application/json', ...options.headers },
      signal: AbortSignal.timeout(10000),
    });
  } catch {
    throw new Error('Could not connect to the portfolio API.');
  }

  const result = await response.json().catch(() => null);
  if (!response.ok) {
    /** @type {PortfolioApiError} */
    const error = Object.assign(
      new Error(Array.isArray(result?.detail) ? 'The submitted information is invalid.' : result?.detail || 'The API request could not be completed.'),
      {
        status: response.status,
        details: Array.isArray(result?.detail) ? result.detail : [],
      },
    );
    throw error;
  }

  return result;
}

/** @returns {Promise<Project[]>} */
export function getProjects() {
  return request('/projects');
}

/**
 * @param {ContactSubmission} formData
 * @returns {Promise<ContactSubmissionResult>}
 */
export function submitContactForm(formData) {
  return request('/contact', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(formData),
  });
}

/** @param {unknown} error @returns {error is PortfolioApiError} */
export function isPortfolioApiError(error) {
  return error instanceof Error && 'status' in error && 'details' in error;
}
