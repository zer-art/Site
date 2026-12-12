import { useState } from 'react';
import { Download, Menu, X } from 'lucide-react';

const NAV_LINKS = [
  { id: 'overview', label: 'Overview' },
  { id: 'projects', label: 'Projects' },
  { id: 'experience', label: 'Experience' },
  { id: 'open-source', label: 'Open Source' },
  { id: 'education', label: 'Education & Skills' },
];

const Navbar = ({ activePage, onNavigate, resumeFilename, profileName }) => {
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleSelect = (pageId) => {
    setMobileOpen(false);
    onNavigate(pageId);
  };

  const firstName = (profileName || 'Pawan').split(' ')[0];
  const resumeHref = `./resumes/${resumeFilename}`;

  return (
    <header className="sticky top-0 z-40 border-b border-white/[0.08] bg-[#09090b]/85 backdrop-blur-md">
      <a href="#content" className="skip-link">
        Skip to main content
      </a>

      <div className="mx-auto flex max-w-5xl items-center justify-between gap-4 px-5 py-3.5 sm:px-8">
        <a
          href="#overview"
          onClick={(e) => {
            e.preventDefault();
            handleSelect('overview');
          }}
          className="font-mono text-sm font-semibold tracking-tight text-zinc-100 hover:text-emerald-400 transition-colors"
        >
          {firstName.toLowerCase()}
          <span className="text-emerald-400">.dev</span>
        </a>

        <nav aria-label="Primary" className="hidden md:flex items-center gap-1">
          <ul className="flex items-center gap-1">
            {NAV_LINKS.map((link) => {
              const isCurrent = activePage === link.id;
              return (
                <li key={link.id}>
                  <button
                    type="button"
                    aria-current={isCurrent ? 'page' : undefined}
                    onClick={() => handleSelect(link.id)}
                    className={`relative rounded-md px-3 py-1.5 text-sm font-medium transition-colors ${
                      isCurrent
                        ? 'text-zinc-100 bg-white/[0.07]'
                        : 'text-zinc-400 hover:text-zinc-100 hover:bg-white/[0.04]'
                    }`}
                  >
                    {link.label}
                    {isCurrent && (
                      <span
                        aria-hidden="true"
                        className="absolute inset-x-3 -bottom-[15px] h-0.5 bg-emerald-400 rounded-full"
                      />
                    )}
                  </button>
                </li>
              );
            })}
          </ul>
        </nav>

        <div className="flex items-center gap-2">
          <a
            href={resumeHref}
            download
            className="inline-flex items-center gap-1.5 rounded-md border border-emerald-400/30 bg-emerald-400/10 px-3 py-1.5 text-xs font-semibold text-emerald-300 hover:bg-emerald-400/20 hover:text-emerald-200 transition-colors"
          >
            <Download size={14} aria-hidden="true" />
            <span>Resume</span>
          </a>

          <button
            type="button"
            className="inline-flex md:hidden items-center justify-center rounded-md border border-white/10 p-1.5 text-zinc-300 hover:bg-white/5 hover:text-white"
            aria-expanded={mobileOpen}
            aria-controls="mobile-nav"
            aria-label={mobileOpen ? 'Close navigation menu' : 'Open navigation menu'}
            onClick={() => setMobileOpen((prev) => !prev)}
          >
            {mobileOpen ? (
              <X size={18} aria-hidden="true" />
            ) : (
              <Menu size={18} aria-hidden="true" />
            )}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <nav
          id="mobile-nav"
          aria-label="Mobile"
          className="md:hidden border-t border-white/[0.08] bg-[#09090b] px-5 py-3"
        >
          <ul className="flex flex-col gap-1">
            {NAV_LINKS.map((link) => {
              const isCurrent = activePage === link.id;
              return (
                <li key={link.id}>
                  <button
                    type="button"
                    aria-current={isCurrent ? 'page' : undefined}
                    onClick={() => handleSelect(link.id)}
                    className={`w-full text-left rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                      isCurrent
                        ? 'bg-emerald-400/10 text-emerald-300 border-l-2 border-emerald-400'
                        : 'text-zinc-400 hover:bg-white/[0.04] hover:text-zinc-100'
                    }`}
                  >
                    {link.label}
                  </button>
                </li>
              );
            })}
          </ul>
        </nav>
      )}
    </header>
  );
};

export default Navbar;
