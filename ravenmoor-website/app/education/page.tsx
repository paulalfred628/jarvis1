import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Ravenmoor Academy — The Consulting Mind",
  description:
    "Ravenmoor Academy. Home of The Consulting Mind — a serialised interactive narrative in anime/manhwa motion comic format. Characters: Sherlock/Taz, Watson/Roger, Irene, Callum.",
};

const REDBUBBLE_SHOP = "https://www.redbubble.com/people/ConsultingMind/shop";

const characters = [
  {
    codename: "Sherlock / Taz",
    role: "Lead",
    desc: "The razor-minded lead. Sees patterns where others see noise. Operates with precision and not a little arrogance.",
  },
  {
    codename: "Watson / Roger",
    role: "Chronicler",
    desc: "The anchor. Keeps Taz in contact with the real. Writes everything down. More perceptive than he lets on.",
  },
  {
    codename: "Irene",
    role: "Catalyst",
    desc: "Autonomous. Unpredictable. Appears when the case changes shape. Her motives are never fully legible.",
  },
  {
    codename: "Callum",
    role: "Operative",
    desc: "Field agent. Practical where the others are theoretical. Loyalty is real; trust is provisional.",
  },
];

export default function EducationPage() {
  return (
    <div className="max-w-5xl mx-auto px-4 pt-16 pb-20">
      {/* Header */}
      <div className="mb-12">
        <span className="text-xs text-education tracking-widest uppercase font-medium">
          Ravenmoor Academy
        </span>
        <h1 className="text-3xl md:text-4xl font-light tracking-tight mt-3 mb-4">
          The Consulting Mind
        </h1>
        <p className="text-raven-dim text-base leading-relaxed max-w-2xl">
          A serialised interactive narrative in anime/manhwa motion comic format.
          Deduction, consequence, and the architecture of a working mind —
          told through voice, panel, and choice.
        </p>
      </div>

      {/* Format badges */}
      <div className="flex flex-wrap gap-2 mb-12">
        {[
          "Serialised Narrative",
          "Motion Comic",
          "Interactive",
          "ElevenLabs Voices",
          "Midjourney Panels",
        ].map((badge) => (
          <span
            key={badge}
            className="text-xs text-education border border-education/30 rounded-sm px-2.5 py-1 tracking-wide"
          >
            {badge}
          </span>
        ))}
      </div>

      <hr className="section-rule" />

      {/* About the project */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-12 mb-16">
        <div>
          <h2 className="text-lg font-medium mb-4">About the project</h2>
          <div className="prose-raven space-y-3">
            <p>
              The Consulting Mind is a long-form serialised story that runs as both
              a reading experience and an interactive one. Each arc follows a
              case — a problem, a system, a question — and the cast work through
              it across chapters that combine static manga panels, voiced dialogue,
              and reader decision points.
            </p>
            <p>
              Panels are generated with Midjourney for the manhwa aesthetic.
              Character voices use ElevenLabs — consistent across every chapter.
              The format is designed for mobile reading and is episodic enough
              to be picked up anywhere.
            </p>
          </div>
        </div>
        <div>
          <h2 className="text-lg font-medium mb-4">What it teaches</h2>
          <div className="prose-raven space-y-3">
            <p>
              Each case is built around a real analytical framework — systems
              thinking, logical inference, decision theory, research methodology.
              The narrative embeds the method without naming it. Readers absorb
              the structure by following the characters through it.
            </p>
            <p>
              This is education as entertainment. Not a course with a story bolted
              on. A story that is the course.
            </p>
          </div>
        </div>
      </div>

      <hr className="section-rule" />

      {/* Characters */}
      <div className="mb-16">
        <h2 className="text-lg font-medium mb-6">Cast</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {characters.map((c) => (
            <div
              key={c.codename}
              className="bg-raven-surface border border-raven-border rounded-sm p-5"
            >
              <div className="flex items-center justify-between mb-2">
                <p className="text-sm font-medium text-raven-text">{c.codename}</p>
                <span className="text-xs text-education border border-education/20 rounded-sm px-2 py-0.5">
                  {c.role}
                </span>
              </div>
              <p className="text-xs text-raven-dim leading-relaxed">{c.desc}</p>
            </div>
          ))}
        </div>
      </div>

      <hr className="section-rule" />

      {/* Status */}
      <div className="bg-raven-surface border border-education/20 rounded-sm p-6 mb-12">
        <h2 className="text-sm text-education tracking-wider uppercase font-medium mb-3">
          Current Status
        </h2>
        <p className="text-raven-dim text-sm leading-relaxed max-w-2xl mb-4">
          The Consulting Mind is in active development. Chapter production is
          underway. The first arc will be released here and via Ravenmoor Academy
          when ready. No release date is being announced — chapters release when
          they are finished.
        </p>
        <p className="text-xs text-raven-muted">
          Follow progress and get early access via Ko-fi.
        </p>
      </div>

      {/* Merchandise */}
      <div>
        <h2 className="text-lg font-medium mb-3">Merchandise</h2>
        <p className="text-raven-dim text-sm leading-relaxed max-w-xl mb-5">
          Character art and design prints available at the ConsultingMind shop on
          Redbubble. Ships worldwide.
        </p>
        <a
          href={REDBUBBLE_SHOP}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-2 text-sm text-education border border-education/40 hover:border-education rounded-sm px-4 py-2.5 transition-colors"
        >
          ConsultingMind Shop &rarr;
        </a>
      </div>
    </div>
  );
}
