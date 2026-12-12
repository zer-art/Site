import { ExternalLink } from 'lucide-react';

/**
 * Render inline **bold** and [label](url) spans safely without dangerouslySetInnerHTML.
 */
export function renderInlineMarkdown(text) {
  if (!text) return null;
  const regex = /(\[[^\]]+\]\([^)]+\))|(\*\*[^*]+\*\*)/g;
  const parts = String(text).split(regex);

  return parts.map((part, idx) => {
    if (!part) return null;

    if (part.startsWith('[') && part.includes('](')) {
      const match = part.match(/^\[([^\]]+)\]\((https?:\/\/[^)]+)\)$/);
      if (match) {
        return (
          <a
            key={idx}
            href={match[2]}
            target="_blank"
            rel="noopener noreferrer"
            className="text-emerald-400 hover:text-emerald-300 underline decoration-emerald-400/40 underline-offset-4 inline-flex items-center gap-1 font-medium"
          >
            <span>{match[1]}</span>
            <ExternalLink size={12} aria-hidden="true" />
          </a>
        );
      }
    }

    if (part.startsWith('**') && part.endsWith('**')) {
      return (
        <strong key={idx} className="text-zinc-100 font-semibold">
          {part.slice(2, -2)}
        </strong>
      );
    }

    return part;
  });
}

export function normalizeUrl(url) {
  if (!url) return '#';
  const str = String(url).trim();
  return str.startsWith('http://') || str.startsWith('https://') ? str : `https://${str}`;
}

export function getActiveSummary(profile, resumes, activeRole) {
  if (activeRole === 'master' || !resumes[activeRole]) {
    return profile.summary || '';
  }
  const cfg = resumes[activeRole];
  if (cfg.summary_type === 'custom' && cfg.custom_summary_text) {
    return cfg.custom_summary_text;
  }
  if (cfg.summary_type === 'preset' && cfg.summary_key) {
    return profile.custom_summaries?.[cfg.summary_key] || profile.summary || '';
  }
  return profile.summary || '';
}

export function classifyProject(project) {
  const tags = (project.tags || []).map((t) => t.toLowerCase());
  const name = (project.name || '').toLowerCase();

  const isLLM =
    tags.some((t) =>
      ['langchain', 'rag', 'rag pipelines', 'gemini', 'gemini/openai api', 'openai', 'llm', 'prompt engineering', 'groq'].includes(t)
    ) ||
    name.includes('chatbot') ||
    name.includes('agent') ||
    name.includes('sql query') ||
    name.includes('aivox');

  if (isLLM) return 'llm';

  const isCV =
    tags.some((t) =>
      ['computer vision', 'opencv', 'cnn', 'mediapipe', 'tensorflow', 'keras', 'kornia', 'deepface'].includes(t)
    ) ||
    name.includes('pneumonia') ||
    name.includes('digit') ||
    name.includes('vision');

  if (isCV) return 'cv';

  const isML =
    tags.some((t) =>
      ['machine learning', 'scikit-learn', 'decision trees', 'bert', 'tf-idf', 'nlp', 'reinforcement learning'].includes(t)
    ) ||
    name.includes('spam') ||
    name.includes('classification') ||
    name.includes('predictive') ||
    name.includes('railflow');

  if (isML) return 'ml';

  return 'se';
}
