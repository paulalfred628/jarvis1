import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Ravenmoor — Music",
  description:
    "Hull spoken word and hip hop. Audio work and performances by Paul Alfred Oldridge.",
};

export default function MusicPage() {
  return (
    <div className="max-w-5xl mx-auto px-4 pt-16 pb-20">
      {/* Header */}
      <div className="mb-12">
        <span className="text-xs text-music tracking-widest uppercase font-medium">
          Ravenmoor
        </span>
        <h1 className="text-3xl md:text-4xl font-light tracking-tight mt-3 mb-4">
          Music
        </h1>
        <p className="text-raven-dim text-base leading-relaxed max-w-2xl">
          Hull spoken word and hip hop. Audio work, performances, and recordings
          by Paul Alfred Oldridge.
        </p>
      </div>

      {/* Placeholder */}
      <div className="border border-raven-border rounded-sm p-10 text-center">
        <div className="w-12 h-12 rounded-full border border-music/30 flex items-center justify-center mx-auto mb-4">
          <svg
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.5"
            className="text-music/60"
          >
            <circle cx="12" cy="12" r="10" />
            <polygon points="10 8 16 12 10 16 10 8" fill="currentColor" stroke="none" />
          </svg>
        </div>
        <p className="text-sm text-raven-dim mb-2">Content coming soon</p>
        <p className="text-xs text-raven-muted max-w-xs mx-auto">
          Audio tracks, performance recordings, and projects are being prepared.
          Check back, or follow via Ko-fi for updates.
        </p>
      </div>

      {/* Location context */}
      <div className="mt-12 grid grid-cols-1 sm:grid-cols-2 gap-3">
        {[
          {
            label: "Based in",
            value: "Hull, UK",
          },
          {
            label: "Genre",
            value: "Spoken word / hip hop",
          },
        ].map((item) => (
          <div
            key={item.label}
            className="bg-raven-surface border border-raven-border rounded-sm p-4"
          >
            <p className="text-xs text-raven-muted tracking-wider uppercase mb-1">
              {item.label}
            </p>
            <p className="text-sm text-raven-dim">{item.value}</p>
          </div>
        ))}
      </div>

      <p className="mt-12 text-xs text-raven-muted">
        Bookings and enquiries:{" "}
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
