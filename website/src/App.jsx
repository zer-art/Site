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
    subtitle: 'Selected PRs and contributions across Google DeepMind, Kornia, and Open Climate Fix.',
  },
  education: {
    title: 'Education, Skills & Certifications',
    subtitle: 'Academic background, technical stack, and verified credentials.',
  },
};

function App() {
  const { profile = {}, portfolio = {} } = data;
  const [activePage, setActivePage] = useState('overview');

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const pageQuery = params.get('page');
    if (pageQuery && PAGES.includes(pageQuery)) {
      setActivePage(pageQuery);
    }
  }, []);

  const handleNavigate = (page) => {
    setActivePage(page);
    const params = new URLSearchParams();
    if (page && page !== 'overview') params.set('page', page);
    const qs = params.toString();
    window.history.pushState({}, '', `${window.location.pathname}${qs ? `?${qs}` : ''}`);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const allProjects = useMemo(() => profile.projects || [], [profile.projects]);
  const allOS = useMemo(() => profile.open_source || [], [profile.open_source]);

  const featuredProjects = useMemo(() => {
    const names = portfolio.featuredProjects;
    if (!Array.isArray(names) || names.length === 0) return allProjects.slice(0, 4);
    const byName = new Map(allProjects.map((p) => [p.name, p]));
    return names.map((n) => byName.get(n)).filter(Boolean);
  }, [allProjects, portfolio.featuredProjects]);

  const featuredOS = useMemo(
    () => allOS.slice(0, portfolio.featuredOpenSourceCount || 4),
    [allOS, portfolio.featuredOpenSourceCount]
  );

  const resumeHref = `./${portfolio.publicResume || 'resume.pdf'}`;

  return (
    <div className="min-h-screen flex flex-col bg-[#09090b] text-zinc-200">
      <Navbar
        activePage={activePage}
        onNavigate={handleNavigate}
        resumeHref={resumeHref}
        profileName={profile.name}
      />

      <main className="flex-1">
        {activePage === 'overview' ? (
          <>
            <Hero profile={profile} resumeHref={resumeHref} />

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
              {featuredProjects.length > 0 && (
                <section aria-labelledby="section-projects" className="space-y-5">
                  <div className="flex items-end justify-between gap-4">
                    <div>
                      <p className="font-mono text-xs uppercase tracking-wider text-emerald-400">
                        Projects
                      </p>
                      <h2 id="section-projects" className="text-2xl font-semibold text-zinc-100">
                        Selected Work
                      </h2>
                    </div>
                    {allProjects.length > featuredProjects.length && (
                      <button
                        type="button"
                        onClick={() => handleNavigate('projects')}
                        className="inline-flex items-center gap-1.5 text-sm font-medium text-zinc-400 hover:text-emerald-400 transition-colors"
                      >
                        <span>All {allProjects.length} projects</span>
                        <ArrowRight size={15} aria-hidden="true" />
                      </button>
                    )}
                  </div>
                  <Projects projects={featuredProjects} showFilter={false} />
                </section>
              )}

              {/* Open Source */}
              {featuredOS.length > 0 && (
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
                    {allOS.length > featuredOS.length && (
                      <button
                        type="button"
                        onClick={() => handleNavigate('open-source')}
                        className="inline-flex items-center gap-1.5 text-sm font-medium text-zinc-400 hover:text-emerald-400 transition-colors"
                      >
                        <span>All {allOS.length} PRs</span>
                        <ArrowRight size={15} aria-hidden="true" />
                      </button>
                    )}
                  </div>
                  <OpenSource contributions={featuredOS} showFilter={false} />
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

            {activePage === 'projects' && <Projects projects={allProjects} />}
            {activePage === 'experience' && <Experience experience={profile.experience || []} />}
            {activePage === 'open-source' && <OpenSource contributions={allOS} />}
            {activePage === 'education' && (
              <EducationAndCerts
                education={profile.education || []}
                skills={profile.skills || {}}
                certifications={profile.certifications || []}
              />
            )}
          </div>
        )}
      </main>

      <footer className="border-t border-white/[0.08] py-8">
        <div className="mx-auto max-w-5xl px-5 sm:px-8 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-xs text-zinc-500">
          <span>{profile.name}</span>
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
