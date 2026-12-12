import { useState, useEffect, useMemo } from 'react';
import { ArrowRight } from 'lucide-react';
import data from './data.json';
import Navbar from './components/Navbar';
import Hero from './components/Hero';
import Projects from './components/Projects';
import Experience from './components/Experience';
import OpenSource from './components/OpenSource';
import EducationAndCerts from './components/EducationAndCerts';

const PAGES = ['overview', 'projects', 'experience', 'open-source', 'education'];

const PAGE_HEADINGS = {
  projects: { title: 'Projects', subtitle: 'Selected ML, LLM, Computer Vision, and backend builds.' },
  experience: { title: 'Experience', subtitle: 'Internships and engineering work.' },
  'open-source': {
    title: 'Open Source',
    subtitle: 'Merged PRs and contributions across Google DeepMind, Kornia, and Open Climate Fix.',
  },
  education: {
    title: 'Education, Skills & Certifications',
    subtitle: 'Academic background, technical stack, and verified credentials.',
  },
};

function App() {
  const { profile = {}, resumes = {} } = data;
  const [activeRole, setActiveRole] = useState('master');
  const [activePage, setActivePage] = useState('overview');

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const pageQuery = params.get('page');
    const roleQuery = params.get('role');

    if (pageQuery && PAGES.includes(pageQuery)) {
      setActivePage(pageQuery);
    }
    if (roleQuery) {
      const normalized = roleQuery.toLowerCase().replace(/-/g, '_');
      const matched = Object.keys(resumes).find(
        (key) => key.toLowerCase().replace(/-/g, '_') === normalized
      );
      if (matched) setActiveRole(matched);
    }
  }, [resumes]);

  const pushUrl = (role, page) => {
    const params = new URLSearchParams();
    if (role && role !== 'master') params.set('role', role.replace(/_/g, '-'));
    if (page && page !== 'overview') params.set('page', page);
    const qs = params.toString();
    window.history.pushState({}, '', `${window.location.pathname}${qs ? `?${qs}` : ''}`);
  };

  const handleRoleChange = (role) => {
    setActiveRole(role);
    pushUrl(role, activePage);
  };

  const handleNavigate = (page) => {
    setActivePage(page);
    pushUrl(activeRole, page);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const roleConfig = activeRole !== 'master' ? resumes[activeRole] : null;

  const visibleProjects = useMemo(() => {
    const all = profile.projects || [];
    if (!roleConfig) return all;

    const projCfg = roleConfig.projects || [];
    const allowed = Array.isArray(projCfg) ? projCfg : Object.keys(projCfg);
    const overrides = Array.isArray(projCfg) ? {} : projCfg;

    return all
      .filter((p) => allowed.includes(p.name))
      .map((p) => {
        const version = overrides[p.name] || 'default';
        if (version !== 'default' && p.versions?.[version]) {
          return { ...p, ...p.versions[version] };
        }
        return p;
      });
  }, [profile.projects, roleConfig]);

  const visibleOS = useMemo(() => {
    const all = profile.open_source || [];
    if (!roleConfig) return all;
    if (roleConfig.open_source_enabled === false) return [];
    const allowed = roleConfig.open_source || [];
    return all.filter((item) => {
      const repoPr = `${item.project || ''} ${item.pr_number || ''}`.trim();
      return allowed.includes(item.title) || allowed.includes(item.url) || allowed.includes(repoPr);
    });
  }, [profile.open_source, roleConfig]);

  const visibleSkills = useMemo(() => {
    const all = profile.skills || {};
    if (!roleConfig || !roleConfig.skills) return all;
    const allowed = new Set(roleConfig.skills.map((s) => s.trim().toLowerCase()));
    const filtered = {};
    for (const [cat, items] of Object.entries(all)) {
      const kept = items.filter((s) => allowed.has(s.trim().toLowerCase()));
      if (kept.length > 0) filtered[cat] = kept;
    }
    return filtered;
  }, [profile.skills, roleConfig]);

  const resumeFilename =
    activeRole !== 'master' && resumes[activeRole]
      ? `${activeRole}_resume.pdf`
      : 'PythonDev_resume.pdf';

  return (
    <div className="min-h-screen flex flex-col bg-[#09090b] text-zinc-200">
      <Navbar
        activePage={activePage}
        onNavigate={handleNavigate}
        resumeFilename={resumeFilename}
        profileName={profile.name}
      />

      <main className="flex-1">
        {activePage === 'overview' ? (
          <>
            <Hero
              profile={profile}
              resumes={resumes}
              activeRole={activeRole}
              onRoleChange={handleRoleChange}
              resumeFilename={resumeFilename}
            />

            <div className="mx-auto max-w-5xl px-5 py-14 sm:px-8 space-y-16">
              {/* Experience */}
              {profile.experience?.length > 0 && (
                <section aria-labelledby="section-experience" className="space-y-5">
                  <div className="flex items-end justify-between gap-4">
                    <div>
                      <p className="font-mono text-xs uppercase tracking-wider text-emerald-400">
                        Experience
                      </p>
                      <h2 id="section-experience" className="text-2xl font-semibold text-zinc-100">
                        Recent Roles
                      </h2>
                    </div>
                  </div>
                  <Experience experience={profile.experience} />
                </section>
              )}

              {/* Featured Projects */}
              {visibleProjects.length > 0 && (
                <section aria-labelledby="section-projects" className="space-y-5">
                  <div className="flex items-end justify-between gap-4">
                    <div>
                      <p className="font-mono text-xs uppercase tracking-wider text-emerald-400">
                        Projects
                      </p>
                      <h2 id="section-projects" className="text-2xl font-semibold text-zinc-100">
                        {activeRole === 'master' ? 'Selected Work' : 'Role-Tailored Projects'}
                      </h2>
                    </div>
                    <button
                      type="button"
                      onClick={() => handleNavigate('projects')}
                      className="inline-flex items-center gap-1.5 text-sm font-medium text-zinc-400 hover:text-emerald-400 transition-colors"
                    >
                      <span>All {(profile.projects || []).length} projects</span>
                      <ArrowRight size={15} aria-hidden="true" />
                    </button>
                  </div>
                  <Projects
                    projects={activeRole === 'master' ? visibleProjects.slice(0, 4) : visibleProjects}
                    showFilter={false}
                  />
                </section>
              )}

              {/* Open Source */}
              {visibleOS.length > 0 && (
                <section aria-labelledby="section-oss" className="space-y-5">
                  <div className="flex items-end justify-between gap-4">
                    <div>
                      <p className="font-mono text-xs uppercase tracking-wider text-emerald-400">
                        Open Source
                      </p>
                      <h2 id="section-oss" className="text-2xl font-semibold text-zinc-100">
                        Selected Contributions
                      </h2>
                    </div>
                    <button
                      type="button"
                      onClick={() => handleNavigate('open-source')}
                      className="inline-flex items-center gap-1.5 text-sm font-medium text-zinc-400 hover:text-emerald-400 transition-colors"
                    >
                      <span>All {(profile.open_source || []).length} PRs</span>
                      <ArrowRight size={15} aria-hidden="true" />
                    </button>
                  </div>
                  <OpenSource
                    contributions={activeRole === 'master' ? visibleOS.slice(0, 4) : visibleOS}
                    showFilter={false}
                  />
                </section>
              )}

              {/* Education & Skills Preview CTA */}
              <section aria-labelledby="section-credentials" className="surface-card p-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                  <h2 id="section-credentials" className="text-base font-semibold text-zinc-100">
                    Education, Technical Skills & Certifications
                  </h2>
                  <p className="mt-1 text-sm text-zinc-400">
                    {(profile.education || []).map((e) => `${e.degree} (${e.duration})`).join(' · ')}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => handleNavigate('education')}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-white/15 px-3.5 py-2 text-sm font-medium text-zinc-200 hover:border-emerald-400/40 hover:text-emerald-300 transition-colors shrink-0"
                >
                  <span>View Credentials</span>
                  <ArrowRight size={15} aria-hidden="true" />
                </button>
              </section>
            </div>
          </>
        ) : (
          <div className="mx-auto max-w-5xl px-5 py-12 sm:px-8 space-y-8">
            <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 border-b border-white/[0.08] pb-6">
              <div>
                <h1 id="content" tabIndex={-1} className="text-3xl font-bold text-zinc-50 focus:outline-none">
                  {PAGE_HEADINGS[activePage]?.title}
                </h1>
                <p className="mt-1.5 text-sm text-zinc-400">
                  {PAGE_HEADINGS[activePage]?.subtitle}
                </p>
              </div>
              <button
                type="button"
                onClick={() => handleNavigate('overview')}
                className="text-sm font-medium text-zinc-400 hover:text-emerald-400 transition-colors self-start sm:self-auto"
              >
                ← Back to Overview
              </button>
            </div>

            {activePage === 'projects' && <Projects projects={profile.projects || []} />}
            {activePage === 'experience' && <Experience experience={profile.experience || []} />}
            {activePage === 'open-source' && <OpenSource contributions={profile.open_source || []} />}
            {activePage === 'education' && (
              <EducationAndCerts
                education={profile.education || []}
                skills={visibleSkills}
                certifications={profile.certifications || []}
              />
            )}
          </div>
        )}
      </main>

      <footer className="border-t border-white/[0.08] py-8">
        <div className="mx-auto max-w-5xl px-5 sm:px-8 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-xs text-zinc-500">
          <span>
            {profile.name} · Built from <code className="font-mono text-zinc-400">data/profile.yaml</code>
          </span>
          <div className="flex items-center gap-4">
            {profile.email && (
              <a href={`mailto:${profile.email}`} className="hover:text-zinc-300 transition-colors">
                {profile.email}
              </a>
            )}
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
