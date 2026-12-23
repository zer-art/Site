import { ArrowUpRight, MapPin } from 'lucide-react';
import { renderInlineMarkdown } from '../utils/format';

const Experience = ({ experience }) => {
  if (!experience?.length) return null;

  return (
    <div className="space-y-4">
      {experience.map((exp, idx) => (
        <article key={`${exp.organization}-${idx}`} className="surface-card p-6">
          <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2">
            <div>
              <h3 className="text-lg font-semibold text-zinc-100">{exp.position}</h3>
              <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-zinc-400">
                {exp.link ? (
                  <a
                    href={exp.link}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 font-medium text-emerald-400 hover:text-emerald-300"
                  >
                    <span>{exp.organization}</span>
                    <ArrowUpRight size={14} aria-hidden="true" />
                  </a>
                ) : (
                  <span className="font-medium text-zinc-200">{exp.organization}</span>
                )}
                {exp.location && (
                  <span className="inline-flex items-center gap-1 text-xs text-zinc-500">
                    <MapPin size={12} aria-hidden="true" />
                    {exp.location}
                  </span>
                )}
              </div>
            </div>

            {exp.duration && (
              <span className="font-mono text-xs text-zinc-400 shrink-0">
                {exp.duration}
              </span>
            )}
          </div>

          {exp.achievements?.length > 0 && (
            <ul className="mt-4 space-y-2 text-sm text-zinc-300">
              {exp.achievements.map((item, i) => (
                <li key={i} className="flex items-start gap-2.5">
                  <span
                    className="mt-2 h-1 w-1 rounded-full bg-emerald-400 shrink-0"
                    aria-hidden="true"
                  />
                  <span className="leading-relaxed">{renderInlineMarkdown(item)}</span>
                </li>
              ))}
            </ul>
          )}
        </article>
      ))}
    </div>
  );
};

export default Experience;
