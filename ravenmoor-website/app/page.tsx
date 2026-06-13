import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Ravenmoor",
  description:
    "Ravenmoor — Paul Alfred Oldridge. Independent researcher, creator, and entrepreneur. Hull, UK.",
};

const sections = [
  {
    href: "/mobility",
    label: "Mobility",
    accent: "text-mobility border-mobility/30 hover:border-mobility/70",
    dot: "bg-mobility",
    desc: "Solar charging kit for mobility scooters. UK Registered Design.",
  },
  {
    href: "/publishing",
    label: "Publishing",
    accent: "text-publishing border-publishing/30 hover:border-publishing/70",
    dot: "bg-publishing",
    desc: "Paul Alfred — The Walking Shore and forthcoming titles.",
  },
  {
    href: "/education",
    label: "Ravenmoor Academy",
    accent: "text-education border-education/30 hover:border-education/70",
    dot: "bg-education",
    desc: "The Consulting Mind — serialised interactive narrative.",
  },
  {
    href: "/research",
    label: "Research",
    accent: "text-research border-research/30 hover:border-research/70",
    dot: "bg-research",
    desc: "Late Pleistocene Catastrophe framework. ORCID: 0009-0003-9051-8646.",
  },
  {
    href: "/music",
    label: "Music",
    accent: "text-music border-music/30 hover:border-music/70",
    dot: "bg-music",
    desc: "Hull spoken word and hip hop.",
  },
];

export default function Home() {
  return (
    <div className="max-w-5xl mx-auto px-4 pt-20 pb-16">
      {/* Brand mark */}
      <div className="mb-16">
        <h1 className="text-3xl md:text-4xl font-light tracking-tight text-raven-text mb-6">
          Ravenmoor
        </h1>
        <p className="text-raven-dim text-base md:text-lg leading-relaxed max-w-2xl">
          Paul Alfred Oldridge — independent researcher, creator, and entrepreneur
          operating simultaneously across business, publishing, research, education,
          and music. Based in Hull, UK. Everything here is real work in progress,
          not a prospectus.
        </p>
      </div>

      {/* Section grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {sections.map((s) => (
          <Link
            key={s.href}
            href={s.href}
            className={`group border rounded-sm p-5 transition-all duration-200 ${s.accent} bg-raven-surface`}
          >
            <div className="flex items-center gap-2 mb-2">
              <span className={`w-1.5 h-1.5 rounded-full ${s.dot} flex-shrink-0`} />
              <span className="text-sm font-medium tracking-wide">{s.label}</span>
              <span className="ml-auto text-raven-muted group-hover:text-raven-dim transition-colors text-lg leading-none">
                &rarr;
              </span>
            </div>
            <p className="text-xs text-raven-muted leading-relaxed pl-3.5">
              {s.desc}
            </p>
          </Link>
        ))}
      </div>

      {/* Minimal contact line */}
      <p className="mt-16 text-xs text-raven-muted">
        General enquiries:{" "}
        <a
          href="mailto:paulalfred628@gmail.com"
          className="text-raven-dim hover:text-raven-text transition-colors underline underline-offset-2"
        >
          paulalfred628@gmail.com
        </a>
      </p>
    </div>
  );
}
