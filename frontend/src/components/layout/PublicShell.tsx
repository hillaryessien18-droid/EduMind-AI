import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import Logo from "./Logo";

const REPO_URL = "https://github.com/hillaryessien18-droid/EduMind-AI";

/** Header and footer for public pages (landing, about). Signed-in visitors get a way back to their dashboard. */
export default function PublicShell({ children }: { children: ReactNode }) {
  const { user } = useAuth();
  return (
    <div className="flex min-h-screen flex-col bg-canvas dark:bg-navy-900">
      <header className="mx-auto flex w-full max-w-6xl items-center justify-between gap-3 px-6 py-5">
        <Link to="/" className="flex items-center gap-2 text-lg font-semibold"><Logo className="h-8 w-8" /> EduMind AI</Link>
        <nav className="flex items-center gap-1 sm:gap-2">
          <Link to="/about" className="btn-ghost hidden sm:inline-flex">About</Link>
          <Link to="/about#faq" className="btn-ghost hidden sm:inline-flex">FAQ</Link>
          {user ? (
            <Link to="/dashboard" className="btn-primary">Go to dashboard</Link>
          ) : (
            <>
              <Link to="/login" className="btn-ghost">Sign in</Link>
              <Link to="/register" className="btn-primary">Get started</Link>
            </>
          )}
        </nav>
      </header>
      <main className="flex-1">{children}</main>
      <footer className="border-t border-slate-200 bg-white dark:border-white/10 dark:bg-navy-800">
        <div className="mx-auto grid max-w-6xl gap-8 px-6 py-10 text-sm sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <p className="flex items-center gap-2 font-semibold"><Logo className="h-6 w-6" /> EduMind AI</p>
            <p className="mt-2 text-slate-500">Personal AI tutoring, structured courses and progress you can actually see.</p>
          </div>
          <FooterLinks title="Product" links={[
            ["/about#how-it-works", "How it works"], ["/about#features", "Features"], ["/about#roadmap", "Roadmap"],
          ]} />
          <FooterLinks title="Help" links={[
            ["/about#faq", "FAQ"], ["/about#privacy", "Privacy & security"], ["/about", "About EduMind"],
          ]} />
          <div>
            <p className="font-semibold">Account</p>
            <ul className="mt-2 space-y-1.5 text-slate-500">
              {user ? (
                <li><Link to="/dashboard" className="hover:text-brand-600">Dashboard</Link></li>
              ) : (
                <>
                  <li><Link to="/register" className="hover:text-brand-600">Create an account</Link></li>
                  <li><Link to="/login" className="hover:text-brand-600">Sign in</Link></li>
                </>
              )}
              <li><a href={REPO_URL} target="_blank" rel="noreferrer" className="hover:text-brand-600">Source code on GitHub</a></li>
            </ul>
          </div>
        </div>
        <p className="pb-8 text-center text-xs text-slate-400">© {new Date().getFullYear()} EduMind AI · Open source under the MIT License</p>
      </footer>
    </div>
  );
}

function FooterLinks({ title, links }: { title: string; links: [string, string][] }) {
  return (
    <div>
      <p className="font-semibold">{title}</p>
      <ul className="mt-2 space-y-1.5 text-slate-500">
        {links.map(([to, label]) => <li key={to}><Link to={to} className="hover:text-brand-600">{label}</Link></li>)}
      </ul>
    </div>
  );
}
