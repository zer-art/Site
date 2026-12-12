import { ArrowUpRight, Award, GraduationCap } from 'lucide-react';
import { renderInlineMarkdown } from '../utils/format';

const EducationAndCerts = ({ education, skills, certifications }) => {
  return (
    <div className="space-y-12">
      {/* Education */}
      {education?.length > 0 && (
        <section aria-labelledby="heading-education" className="space-y-4">
          <h2 id="heading-education" className="text-xl font-semibold text-zinc-100 flex items-center gap-2">
            <GraduationCap size={18} className="text-emerald-400" aria-hidden="true" />
            <span>Education</span>
          </h2>
          <div className="space-y-4">
            {education.map((edu, idx) => (
              <article key={`${edu.institution}-${idx}`} className="surface-card p-6 space-y-3">
                <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2">
                  <div>
                    <h3 className="text-lg font-semibold text-zinc-100">
                      {edu.degree}
                      {edu.field ? ` — ${edu.field}` : ''}
                    </h3>
                    <p className="text-sm text-zinc-400">
                      {edu.institution}
                      {edu.location ? ` · ${edu.location}` : ''}
                    </p>
                  </div>
                  <div className="flex items-center gap-3 font-mono text-xs text-zinc-400 shrink-0">
                    {edu.cgpa && (
                      <span className="rounded border border-emerald-400/30 bg-emerald-400/10 px-2 py-0.5 text-emerald-300">
                        CGPA {edu.cgpa}
                      </span>
                    )}
                    {edu.duration && <span>{edu.duration}</span>}
                  </div>
                </div>

                {edu.description && (
                  <p className="text-sm leading-relaxed text-zinc-400">{edu.description}</p>
                )}

                {edu.achievements?.length > 0 && (
                  <ul className="space-y-1.5 text-sm text-zinc-300">
                    {edu.achievements.map((ach, i) => (
                      <li key={i} className="flex items-start gap-2.5">
                        <span className="mt-2 h-1 w-1 rounded-full bg-emerald-400 shrink-0" aria-hidden="true" />
                        <span>{renderInlineMarkdown(ach)}</span>
                      </li>
                    ))}
                  </ul>
                )}

                {edu.coursework?.length > 0 && (
                  <div className="pt-2 flex flex-wrap gap-1.5">
                    {edu.coursework.map((course, i) => (
                      <span
                        key={i}
                        className="rounded border border-white/[0.08] bg-white/[0.02] px-2 py-0.5 font-mono text-[11px] text-zinc-400"
                      >
                        {course}
                      </span>
                    ))}
                  </div>
                )}
              </article>
            ))}
          </div>
        </section>
      )}

      {/* Skills */}
      {skills && Object.keys(skills).length > 0 && (
        <section aria-labelledby="heading-skills" className="space-y-4">
          <h2 id="heading-skills" className="text-xl font-semibold text-zinc-100">
            Technical Skills
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {Object.entries(skills).map(([category, items]) => (
              <div key={category} className="surface-card p-5 space-y-3">
                <h3 className="font-mono text-xs uppercase tracking-wider text-emerald-400">
                  {category.replace(/_/g, ' ')}
                </h3>
                <ul className="flex flex-wrap gap-1.5">
                  {items.map((skill, idx) => (
                    <li
                      key={`${skill}-${idx}`}
                      className="rounded border border-white/[0.08] bg-white/[0.02] px-2.5 py-1 text-xs text-zinc-300"
                    >
                      {skill}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Certifications */}
      {certifications?.length > 0 && (
        <section aria-labelledby="heading-certs" className="space-y-4">
          <h2 id="heading-certs" className="text-xl font-semibold text-zinc-100 flex items-center gap-2">
            <Award size={18} className="text-emerald-400" aria-hidden="true" />
            <span>Certifications</span>
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {certifications.map((cert, idx) => (
              <article key={`${cert.name}-${idx}`} className="surface-card p-5 flex items-start justify-between gap-3">
                <div>
                  <h3 className="text-sm font-semibold text-zinc-100">{cert.name}</h3>
                  <p className="mt-1 font-mono text-xs text-zinc-400">
                    {cert.issuer}
                    {cert.date ? ` · ${cert.date}` : ''}
                  </p>
                </div>
                {cert.credential_url && (
                  <a
                    href={cert.credential_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    aria-label={`Verify ${cert.name} certificate`}
                    className="inline-flex h-8 w-8 items-center justify-center rounded-md border border-white/10 text-zinc-400 hover:border-emerald-400/40 hover:text-emerald-300 transition-colors shrink-0"
                  >
                    <ArrowUpRight size={15} aria-hidden="true" />
                  </a>
                )}
              </article>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};

export default EducationAndCerts;
