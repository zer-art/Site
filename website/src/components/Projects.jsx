import { useState, lazy, Suspense } from 'react';
import { ArrowUpRight, FolderGit2, GitBranch, ChevronDown, ChevronUp } from 'lucide-react';
import { classifyProject, renderInlineMarkdown } from '../utils/format';

const Mermaid = lazy(() => import('./Mermaid'));

const CATEGORY_LABELS = [
  { id: 'all', label: 'All' },
  { id: 'llm', label: 'LLM & Agents' },
  { id: 'cv', label: 'Computer Vision' },
  { id: 'ml', label: 'ML & Analytics' },
  { id: 'se', label: 'Systems & Tools' },
];

export const ProjectCard = ({ project }) => {
  const [showDiagram, setShowDiagram] = useState(false);

  return (
    <article className="surface-card p-6 flex flex-col justify-between gap-5">
      <div className="space-y-4">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h3 className="text-lg font-semibold text-zinc-100 leading-snug">
              {project.name}
            </h3>
            {(project.date || project.association) && (
              <p className="mt-1 font-mono text-xs text-zinc-500">
                {[project.date, project.association].filter(Boolean).join(' · ')}
              </p>
            )}
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {project.github && (
              <a
                href={project.github}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={`${project.name} source code on GitHub`}
                className="inline-flex h-8 w-8 items-center justify-center rounded-md border border-white/10 text-zinc-400 hover:border-white/25 hover:text-zinc-100 transition-colors"
              >
                <FolderGit2 size={15} aria-hidden="true" />
              </a>
            )}
            {project.url && (
              <a
                href={project.url}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={`${project.name} live demo`}
                className="inline-flex h-8 w-8 items-center justify-center rounded-md border border-white/10 text-zinc-400 hover:border-emerald-400/40 hover:text-emerald-300 transition-colors"
              >
                <ArrowUpRight size={15} aria-hidden="true" />
              </a>
            )}
          </div>
        </div>

        {project.description && (
          <p className="text-sm leading-relaxed text-zinc-400">
            {renderInlineMarkdown(project.description)}
          </p>
        )}

        {project.achievements?.length > 0 && (
          <ul className="space-y-2 text-sm text-zinc-300">
            {project.achievements.map((bullet, idx) => (
              <li key={idx} className="flex items-start gap-2.5">
                <span className="mt-2 h-1 w-1 rounded-full bg-emerald-400 shrink-0" aria-hidden="true" />
                <span className="leading-relaxed">{renderInlineMarkdown(bullet)}</span>
              </li>
            ))}
          </ul>
        )}

        {project.mermaid && (
          <div>
            <button
              type="button"
              aria-expanded={showDiagram}
              onClick={() => setShowDiagram((prev) => !prev)}
              className="inline-flex items-center gap-1.5 rounded-md border border-white/10 bg-white/[0.02] px-2.5 py-1 font-mono text-xs text-zinc-300 hover:border-emerald-400/30 hover:text-emerald-300 transition-colors"
            >
              <GitBranch size={13} aria-hidden="true" />
              <span>{showDiagram ? 'Hide Architecture' : 'View Architecture'}</span>
              {showDiagram ? (
                <ChevronUp size={13} aria-hidden="true" />
              ) : (
                <ChevronDown size={13} aria-hidden="true" />
              )}
            </button>

            {showDiagram && (
              <div className="mt-3">
                <Suspense
                  fallback={
                    <div className="rounded-lg border border-white/10 p-4 font-mono text-xs text-zinc-500">
                      Rendering architecture diagram…
                    </div>
                  }
                >
                  <Mermaid chart={project.mermaid} />
                </Suspense>
              </div>
            )}
          </div>
        )}
      </div>

      {project.tags?.length > 0 && (
        <ul className="flex flex-wrap gap-1.5 pt-3 border-t border-white/[0.06]">
          {project.tags.map((tag, idx) => (
            <li
              key={idx}
              className="rounded border border-white/[0.08] bg-white/[0.02] px-2 py-0.5 font-mono text-[11px] text-zinc-400"
            >
              {tag}
            </li>
          ))}
        </ul>
      )}
    </article>
  );
};

const Projects = ({ projects, showFilter = true }) => {
  const [category, setCategory] = useState('all');

  const visibleProjects =
    category === 'all'
      ? projects
      : projects.filter((p) => classifyProject(p) === category);

  return (
    <div className="space-y-6">
      {showFilter && (
        <div className="flex flex-wrap gap-2" role="group" aria-label="Filter projects by category">
          {CATEGORY_LABELS.map((cat) => {
            const active = category === cat.id;
            return (
              <button
                key={cat.id}
                type="button"
                aria-pressed={active}
                onClick={() => setCategory(cat.id)}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                  active
                    ? 'bg-zinc-100 text-zinc-950'
                    : 'border border-white/10 text-zinc-400 hover:border-white/20 hover:text-zinc-200'
                }`}
              >
                {cat.label}
              </button>
            );
          })}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {visibleProjects.map((project, idx) => (
          <ProjectCard key={`${project.name}-${idx}`} project={project} />
        ))}
      </div>
    </div>
  );
};

export default Projects;
