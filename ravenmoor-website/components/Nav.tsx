"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";

const links = [
  { href: "/", label: "Home" },
  { href: "/mobility", label: "Mobility", accent: "text-mobility" },
  { href: "/publishing", label: "Publishing", accent: "text-publishing" },
  { href: "/education", label: "Academy", accent: "text-education" },
  { href: "/research", label: "Research", accent: "text-research" },
  { href: "/music", label: "Music", accent: "text-music" },
];

export default function Nav() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  return (
    <nav className="sticky top-0 z-50 bg-raven-bg border-b border-raven-border">
      <div className="max-w-5xl mx-auto px-4 h-14 flex items-center justify-between">
        <Link
          href="/"
          className="text-sm font-medium tracking-widest uppercase text-raven-text hover:text-white transition-colors"
        >
          Ravenmoor
        </Link>

        {/* Desktop nav */}
        <div className="hidden md:flex items-center gap-6">
          {links.slice(1).map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={`text-xs tracking-wider uppercase transition-colors ${
                pathname === link.href
                  ? (link.accent ?? "text-white")
                  : "text-raven-dim hover:text-raven-text"
              }`}
            >
              {link.label}
            </Link>
          ))}
        </div>

        {/* Mobile hamburger */}
        <button
          className="md:hidden text-raven-dim hover:text-raven-text transition-colors p-1"
          onClick={() => setOpen(!open)}
          aria-label="Toggle navigation"
        >
          <svg
            width="20"
            height="20"
            viewBox="0 0 20 20"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.5"
          >
            {open ? (
              <>
                <line x1="4" y1="4" x2="16" y2="16" />
                <line x1="16" y1="4" x2="4" y2="16" />
              </>
            ) : (
              <>
                <line x1="3" y1="6" x2="17" y2="6" />
                <line x1="3" y1="10" x2="17" y2="10" />
                <line x1="3" y1="14" x2="17" y2="14" />
              </>
            )}
          </svg>
        </button>
      </div>

      {/* Mobile menu */}
      {open && (
        <div className="md:hidden border-t border-raven-border bg-raven-surface">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              onClick={() => setOpen(false)}
              className={`block px-4 py-3 text-sm tracking-wider border-b border-raven-border last:border-0 transition-colors ${
                pathname === link.href
                  ? (link.accent ?? "text-white")
                  : "text-raven-dim hover:text-raven-text"
              }`}
            >
              {link.label}
            </Link>
          ))}
        </div>
      )}
    </nav>
  );
}
