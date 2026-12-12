import { Download, Mail, MapPin, ArrowUpRight } from 'lucide-react';
import { getActiveSummary, normalizeUrl } from '../utils/format';

const ROLE_LABELS = {
  master: 'All Focus',
  PythonDev: 'Python Dev',
  AiDev: 'AI Dev',
  ai_engineer: 'AI Engineer',
  gs_operations: 'Operations',
};

const Hero = ({
  profile,
  resumes,
  activeRole,
  onRoleChange,
  resumeFilename,
}) => {
  const summary = getActiveSummary(profile, resumes, activeRole);
  const roleKeys = ['master', ...Object.keys(resumes || {})];

  const primaryEducation = (profile.education || []).find((e) => e.cgpa);
  const stats = [
    { label: 'Projects', value: String((profile.projects || []).length) },
    { label: 'Open Source PRs', value: String((profile.open_source || []).length) },
    { label: 'Experience', value: String((profile.experience || []).length) },
    ...(primaryEducation
      ? [{ label: 'B.Sc CGPA', value: String(primaryEducation.cgpa) }]
      : []),
  ];

  const links = [
    { label: 'GitHub', url: profile.github },
    { label: 'LinkedIn', url: profile.linkedin },
    { label: 'LeetCode', url: profile.leetcode },
  ].filter((item) => item.url);

  return (
    <section className="hero-grid border-b border-white/[0.08]">
      <div className="mx-auto max-w-5xl px-5 py-14 sm:px-8 sm:py-20">
        <div className="flex flex-wrap items-center gap-3 text-xs font-mono text-zinc-400 mb-5">
          <span className="inline-flex items-center gap-2 rounded-full border border-emerald-400/25 bg-emerald-400/10 px-2.5 py-1 text-emerald-300">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" aria-hidden="true" />
            Open to AI & Software Engineering Roles
          </span>
          {profile.location && (
            <span className="inline-flex items-center gap-1 text-zinc-400">
              <MapPin size={13} aria-hidden="true" />
              {profile.location}
            </span>
          )}
        </div>

        <h1
          id="content"
          tabIndex={-1}
          className="text-4xl sm:text-5xl font-bold tracking-tight text-zinc-50 focus:outline-none"
        >
          {profile.name}
        </h1>

        <p className="mt-4 max-w-3xl text-base sm:text-lg leading-relaxed text-zinc-400">
          {summary}
        </p>

        {/* Actions */}
        <div className="mt-7 flex flex-wrap items-center gap-3">
          <a
            href={`./resumes/${resumeFilename}`}
            download
            className="inline-flex items-center gap-2 rounded-lg bg-zinc-100 px-4 py-2 text-sm font-semibold text-zinc-950 hover:bg-emerald-400 transition-colors"
          >
            <Download size={15} aria-hidden="true" />
            <span>Download Resume ({ROLE_LABELS[activeRole] || activeRole})</span>
          </a>

          {profile.email && (
            <a
              href={`mailto:${profile.email}`}
              className="inline-flex items-center gap-2 rounded-lg border border-white/15 bg-white/[0.03] px-4 py-2 text-sm font-medium text-zinc-200 hover:border-white/30 hover:bg-white/[0.06] transition-colors"
            >
              <Mail size={15} aria-hidden="true" />
              <span>Email</span>
            </a>
          )}

          {links.map((item) => (
            <a
              key={item.label}
              href={normalizeUrl(item.url)}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 rounded-lg border border-white/10 px-3 py-2 text-sm text-zinc-400 hover:border-white/25 hover:text-zinc-100 transition-colors"
            >
              <span>{item.label}</span>
              <ArrowUpRight size={14} aria-hidden="true" />
            </a>
          ))}
        </div>

        {/* Role Perspective Switcher */}
        {roleKeys.length > 1 && (
          <div className="mt-8 flex flex-wrap items-center gap-2">
            <span className="font-mono text-xs text-zinc-500 mr-1">View as:</span>
            {roleKeys.map((role) => {
              const selected = activeRole === role;
              return (
                <button
                  key={role}
                  type="button"
                  aria-pressed={selected}
                  onClick={() => onRoleChange(role)}
                  className={`rounded-md px-2.5 py-1 font-mono text-xs transition-colors ${
                    selected
                      ? 'bg-emerald-400/15 text-emerald-300 border border-emerald-400/40'
                      : 'bg-white/[0.03] text-zinc-400 border border-white/[0.08] hover:text-zinc-200 hover:border-white/20'
                  }`}
                >
                  {ROLE_LABELS[role] || role}
                </button>
              );
            })}
          </div>
        )}

        {/* Dynamic Stats Bar */}
        <dl className="mt-10 grid grid-cols-2 sm:grid-cols-4 gap-4 border-t border-white/[0.08] pt-6">
          {stats.map((stat) => (
            <div key={stat.label}>
              <dt className="font-mono text-xs uppercase tracking-wider text-zinc-500">
                {stat.label}
              </dt>
              <dd className="mt-1 text-2xl font-semibold tracking-tight text-zinc-100">
                {stat.value}
              </dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  );
};

export default Hero;
