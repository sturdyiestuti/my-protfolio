import { getProjects } from '../lib/api.js';
import type { Project } from '../lib/api-types';

function makeTextElement(tagName: string, className: string, text: string): HTMLElement {
  const element = document.createElement(tagName);
  element.className = className;
  element.textContent = text;
  return element;
}

function makeProjectCard(project: Project, index: number): HTMLElement {
  const article = document.createElement('article');
  article.className = `project-card${project.image ? ' with-image' : ''}`;
  article.dataset.projectId = project.id;

  if (project.image) {
    const figure = document.createElement('figure');
    figure.className = 'project-image';
    const image = document.createElement('img');
    image.src = project.image;
    image.alt = project.image_alt || '';
    image.loading = 'lazy';
    image.width = 1600;
    image.height = 1200;
    figure.append(image);
    article.append(figure);
  }

  const content = document.createElement('div');
  content.className = 'project-content';
  content.append(
    makeTextElement('p', 'project-index', `${String(index + 1).padStart(2, '0')} · ${project.category}`),
    makeTextElement('h4', '', project.name),
    makeTextElement('p', 'project-description', project.description),
  );

  const featuresSection = document.createElement('div');
  featuresSection.append(makeTextElement('p', 'detail-label', 'Main Features'));
  const features = document.createElement('ul');
  features.className = 'feature-list';
  project.features.forEach((feature) => features.append(makeTextElement('li', '', feature)));
  featuresSection.append(features);
  content.append(featuresSection);

  const technologiesSection = document.createElement('div');
  technologiesSection.append(makeTextElement('p', 'detail-label', 'Technologies'));
  const technologies = document.createElement('ul');
  technologies.className = 'tech-list';
  project.technologies.forEach((technology) => technologies.append(makeTextElement('li', '', technology)));
  technologiesSection.append(technologies);
  content.append(technologiesSection);

  const link = document.createElement('a');
  link.className = 'button button-primary project-link';
  link.href = project.github_url;
  link.target = '_blank';
  link.rel = 'noopener noreferrer';
  link.append(document.createTextNode('View on GitHub ↗'));
  content.append(link);
  article.append(content);
  return article;
}

async function loadProjects(): Promise<void> {
  const projectStatus = document.querySelector('#project-api-status');

  try {
    const projects = await getProjects();
    document.querySelectorAll<HTMLElement>('[data-project-category]').forEach((group) => {
      const groupProjects = projects.filter(
        (project) => project.category === group.dataset.projectCategory,
      );
      const grid = group.querySelector('.project-grid');
      if (grid && groupProjects.length > 0) {
        grid.replaceChildren(...groupProjects.map(makeProjectCard));
      }
    });
  } catch {
    if (projectStatus) {
      projectStatus.textContent =
        'The project API is unavailable. Showing the saved project list instead.';
    }
  }
}

void loadProjects();
