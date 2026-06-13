import Link from "next/link";

export default function Footer() {
  return (
    <footer className="border-t border-raven-border mt-20">
      <div className="max-w-5xl mx-auto px-4 py-8 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <p className="text-xs text-raven-muted tracking-wider uppercase">
            Ravenmoor &mdash; Hull, UK
          </p>
          <p className="text-xs text-raven-muted mt-1">
            &copy; {new Date().getFullYear()} Paul Alfred Oldridge. All rights reserved.
          </p>
        </div>
        <nav className="flex flex-wrap gap-4">
          {[
            { href: "/mobility", label: "Mobility" },
            { href: "/publishing", label: "Publishing" },
            { href: "/education", label: "Academy" },
            { href: "/research", label: "Research" },
            { href: "/music", label: "Music" },
          ].map((l) => (
            <Link
              key={l.href}
              href={l.href}
              className="text-xs text-raven-muted hover:text-raven-dim transition-colors tracking-wider uppercase"
            >
              {l.label}
            </Link>
          ))}
        </nav>
      </div>
    </footer>
  );
}
