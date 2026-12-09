export interface Project {
  id: string;
  name: string;
  category: string;
  description: string;
  technologies: string[];
  features: string[];
  github_url: string;
  image: string | null;
  image_alt: string | null;
}

export interface ContactSubmission {
  name: string;
  email: string;
  subject: string;
  message: string;
  website?: string;
}

export interface ContactSubmissionResult {
  accepted: boolean;
  message: string;
}

export interface ValidationIssue {
  loc: Array<string | number>;
}

export interface PortfolioApiError extends Error {
  status: number;
  details: ValidationIssue[];
}
