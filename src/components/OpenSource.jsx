import { useMemo, useState } from 'react';
import { ArrowUpRight, GitPullRequest } from 'lucide-react';

const statusBadgeClass = (status) => {
  const s = (status || '').toLowerCase();
  if (s === 'merged' || s === 'completed' || s === 'closed') {
    return 'border-emerald-400/25 bg-emerald-400/10 text-emerald-300';
  }
  if (s === 'open') {
    return 'border-sky-400/25 bg-sky-400/10 text-sky-300';
  }
  return 'border-white/10 bg-white/[0.04] text-zinc-400';
};

const OpenSource = ({ contributions, showFilter = true }) => {
  const [orgFilter, setOrgFilter] = useState('all');

  const orgs = useMemo(() => {
    const counts = new Map();
    for (const c of contributions || []) {
      const org = (c.project || '').split('/')[0];
      if (org) counts.set(org, (counts.get(org) || 0) + 1);
    }
    return ['all', ...Array.from(counts.keys())];
  }, [contributions]);

  const visible =
    orgFilter === 'all'
      ? contributions
      : contributions.filter((c) => (c.project || '').startsWith(`${orgFilter}/`));

  return (
    <div className="space-y-5">
      {showFilter && orgs.length > 2 && (
        <div className="flex flex-wrap gap-2" role="group" aria-label="Filter contributions by organization">
          {orgs.map((org) => {
            const active = orgFilter === org;
            return (
              <button
                key={org}
                type="button"
                aria-pressed={active}
                onClick={() => setOrgFilter(org)}
                className={`rounded-md px-3 py-1 font-mono text-xs transition-colors ${
                  active
                    ? 'bg-zinc-100 text-zinc-950 font-semibold'
                    : 'border border-white/10 text-zinc-400 hover:border-white/20 hover:text-zinc-200'
                }`}
              >
                {org === 'all' ? 'All Orgs' : org}
              </button>
            );
          })}
        </div>
      )}

      <div className="grid grid-cols-1 gap-3">
        {visible.map((c, idx) => (
          <article
            key={`${c.project}-${c.pr_number || idx}`}
            className="surface-card p-5 flex flex-col sm:flex-row sm:items-start sm:justify-between gap-3"
          >
            <div className="space-y-2 min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1.5 rounded border border-white/10 bg-white/[0.03] px-2 py-0.5 font-mono text-xs text-zinc-200">
                  <GitPullRequest size={12} className="text-emerald-400" aria-hidden="true" />
                  {c.project}
                </span>
                {c.pr_number && (
                  <span className="font-mono text-xs text-zinc-500">{c.pr_number}</span>
                )}
                {c.status && (
                  <span
                    className={`rounded border px-2 py-0.5 font-mono text-[11px] uppercase tracking-wider ${statusBadgeClass(c.status)}`}
                  >
                    {c.status}
                  </span>
                )}
              </div>

              <h3 className="text-base font-medium text-zinc-100 leading-snug">
                {c.url ? (
                  <a
                    href={c.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-start gap-1.5 hover:text-emerald-400 transition-colors"
                  >
                    <span>{c.title}</span>
                    <ArrowUpRight size={14} className="mt-1 shrink-0 text-zinc-500" aria-hidden="true" />
                  </a>
                ) : (
                  c.title
                )}
              </h3>

              {c.description && (
                <p className="text-sm text-zinc-400 leading-relaxed">{c.description}</p>
              )}
            </div>

            <div className="flex sm:flex-col items-center sm:items-end gap-2 shrink-0 font-mono text-xs text-zinc-500">
              {c.date && <span>{c.date}</span>}
              {c.changes && (
                <span className="rounded bg-emerald-400/10 px-2 py-0.5 text-emerald-300">
                  {c.changes}
                </span>
              )}
            </div>
          </article>
        ))}
      </div>
    </div>
  );
};

export default OpenSource;
