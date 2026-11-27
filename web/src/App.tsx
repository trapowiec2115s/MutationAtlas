import { useEffect, useState } from "react";
import Overview from "./pages/Overview";
import Explorer from "./pages/Explorer";
import Statistics from "./pages/Statistics";
import Compare from "./pages/Compare";
import Methods from "./pages/Methods";
import Sources from "./pages/Sources";

const ROUTES = [
  { id: "overview", label: "Overview" },
  { id: "explorer", label: "Molecular explorer" },
  { id: "statistics", label: "Statistics" },
  { id: "compare", label: "Comparison" },
  { id: "methods", label: "Methodology" },
  { id: "sources", label: "Sources & data" },
] as const;
type Route = (typeof ROUTES)[number]["id"];

function readRoute(): Route {
  const h = window.location.hash.replace(/^#\/?/, "").split("?")[0];
  return (ROUTES.find((r) => r.id === h)?.id ?? "overview") as Route;
}

export default function App() {
  const [route, setRoute] = useState<Route>(readRoute);
  const [menu, setMenu] = useState(false);
  useEffect(() => {
    const f = () => { setRoute(readRoute()); setMenu(false); window.scrollTo(0, 0); };
    window.addEventListener("hashchange", f);
    return () => window.removeEventListener("hashchange", f);
  }, []);

  return (
    <div className="min-h-screen bg-ink-950 font-sans text-ink-200">
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-ink-800 focus:p-2">Skip to content</a>
      <header className="sticky top-0 z-40 border-b border-ink-700 bg-ink-950/95 backdrop-blur-sm">
        <div className="mx-auto flex max-w-[1600px] items-center gap-6 px-4 py-2.5">
          <a href="#/overview" className="flex items-center gap-2.5" aria-label="MutationAtlas home">
            <Logo />
            <span className="text-[15px] font-semibold tracking-tight text-ink-100">Mutation<span className="text-teal-400">Atlas</span></span>
          </a>
          <nav aria-label="Main" className="hidden gap-1 lg:flex">
            {ROUTES.map((r) => (
              <a key={r.id} href={`#/${r.id}`} aria-current={route === r.id ? "page" : undefined}
                className={`rounded px-2.5 py-1.5 text-[13px] transition-colors ${route === r.id ? "bg-ink-800 text-ink-100" : "text-ink-400 hover:text-ink-100"}`}>
                {r.label}
              </a>
            ))}
          </nav>
          <div className="ml-auto hidden items-center gap-2 text-[11px] text-amber-300/90 md:flex" title="Not a diagnostic tool">
            <span className="h-1.5 w-1.5 rounded-full bg-amber-400" /> Research use only — not for clinical decisions
          </div>
          <button className="ml-auto rounded border border-ink-600 px-2 py-1 text-sm lg:hidden" aria-expanded={menu} aria-controls="mobile-nav"
            onClick={() => setMenu((m) => !m)}>Menu</button>
        </div>
        {menu && (
          <nav id="mobile-nav" aria-label="Main mobile" className="border-t border-ink-700 px-4 py-2 lg:hidden">
            {ROUTES.map((r) => <a key={r.id} href={`#/${r.id}`} className="block py-1.5 text-sm text-ink-300">{r.label}</a>)}
            <div className="py-1.5 text-xs text-amber-300">Research use only — not for clinical decisions</div>
          </nav>
        )}
      </header>
      <main id="main" className="mx-auto max-w-[1600px] px-4 py-6">
        {route === "overview" && <Overview />}
        {route === "explorer" && <Explorer />}
        {route === "statistics" && <Statistics />}
        {route === "compare" && <Compare />}
        {route === "methods" && <Methods />}
        {route === "sources" && <Sources />}
      </main>
      <footer className="border-t border-ink-700 px-4 py-5 text-xs text-ink-400">
        <div className="mx-auto max-w-[1600px] space-y-1">
          <p><strong className="text-ink-300">Research use only.</strong> MutationAtlas compares a computational predictor with experimental functional assays. It does not diagnose disease, does not estimate any individual's cancer risk, and experimental functional effects are not equivalent to clinical pathogenicity. Structures are AlphaFold predictions, not experimental structures.</p>
          <p>Data: ProteinGym v1.3 · AlphaMissense (Cheng et al. 2023, CC BY 4.0) · AlphaFold DB v6 (CC BY 4.0) · UniProtKB (CC BY 4.0). Author: Tomasz Żurawski, Silesian University of Technology. Code: MIT licence.</p>
        </div>
      </footer>
    </div>
  );
}

function Logo() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="6" cy="7" r="2.4" fill="#2dd4bf" />
      <circle cx="17" cy="5" r="2" fill="#a78bfa" />
      <circle cx="12" cy="13" r="2.6" fill="#fbbf24" />
      <circle cx="18" cy="18" r="2" fill="#a78bfa" />
      <circle cx="6" cy="18" r="1.8" fill="#2dd4bf" />
      <path d="M6 7 L12 13 L17 5 M12 13 L18 18 M12 13 L6 18" stroke="#5b616b" strokeWidth="1" fill="none" />
    </svg>
  );
}
