import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Paul Alfred — Publishing",
  description:
    "Paul Alfred publishing. The Walking Shore — two volumes. Available on Amazon KDP. Direct purchase via Ko-fi. Merchandise at Redbubble (ConsultingMind).",
};

const AMAZON_ID = "paulalfred-20";
const REDBUBBLE_SHOP = "https://www.redbubble.com/people/ConsultingMind/shop";
const KOFI_USERNAME = process.env.NEXT_PUBLIC_KOFI_USERNAME ?? "ravenmoor";

function AmazonLink({
  asin,
  children,
}: {
  asin: string;
  children: React.ReactNode;
}) {
  return (
    <a
      href={`https://www.amazon.co.uk/dp/${asin}?tag=${AMAZON_ID}`}
      target="_blank"
      rel="noopener noreferrer"
      className="inline-flex items-center gap-1.5 text-xs tracking-wider uppercase text-publishing border border-publishing/30 hover:border-publishing/70 rounded-sm px-3 py-1.5 transition-colors"
    >
      {children}
    </a>
  );
}

export default function PublishingPage() {
  const kofiUrl = `https://ko-fi.com/${KOFI_USERNAME}`;

  return (
    <div className="max-w-5xl mx-auto px-4 pt-16 pb-20">
      {/* Header */}
      <div className="mb-12">
        <span className="text-xs text-publishing tracking-widest uppercase font-medium">
          Paul Alfred
        </span>
        <h1 className="text-3xl md:text-4xl font-light tracking-tight mt-3 mb-4">
          Publishing
        </h1>
        <p className="text-raven-dim text-base leading-relaxed max-w-2xl">
          Writing at the intersection of place, memory, and the physical world.
          Available via Amazon KDP and directly through Ko-fi.
        </p>
      </div>

      <hr className="section-rule" />

      {/* Primary title */}
      <div className="mb-16">
        <h2 className="text-xl font-light mb-2">The Walking Shore</h2>
        <p className="text-xs text-raven-muted tracking-wider uppercase mb-6">
          Two Volumes &mdash; Paul Alfred Oldridge
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-8">
          {/* Vol 1 */}
          <div className="bg-raven-surface border border-raven-border rounded-sm p-6">
            <p className="text-xs text-raven-muted tracking-wider uppercase mb-2">
              Volume I
            </p>
            <h3 className="text-base font-medium text-raven-text mb-3">
              The Walking Shore
            </h3>
            <p className="text-sm text-raven-dim leading-relaxed mb-6">
              The first volume. A walk along the shoreline — literal and internal.
              Place, observation, and the slow erosion of certainty.
            </p>
            <div className="flex flex-wrap gap-2">
              <AmazonLink asin="B0C1PLACEHOLDER1">Amazon UK</AmazonLink>
              <a
                href={kofiUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 text-xs tracking-wider uppercase text-raven-dim border border-raven-border hover:border-raven-muted rounded-sm px-3 py-1.5 transition-colors"
              >
                Ko-fi Direct
              </a>
            </div>
          </div>

          {/* Vol 2 */}
          <div className="bg-raven-surface border border-raven-border rounded-sm p-6">
            <p className="text-xs text-raven-muted tracking-wider uppercase mb-2">
              Volume II
            </p>
            <h3 className="text-base font-medium text-raven-text mb-3">
              The Walking Shore
            </h3>
            <p className="text-sm text-raven-dim leading-relaxed mb-6">
              The second volume. Continuation and departure. The shore as a
              threshold — between land and sea, past and present, self and world.
            </p>
            <div className="flex flex-wrap gap-2">
              <AmazonLink asin="B0C1PLACEHOLDER2">Amazon UK</AmazonLink>
              <a
                href={kofiUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 text-xs tracking-wider uppercase text-raven-dim border border-raven-border hover:border-raven-muted rounded-sm px-3 py-1.5 transition-colors"
              >
                Ko-fi Direct
              </a>
            </div>
          </div>
        </div>

        {/* Ko-fi full section */}
        <div className="bg-raven-surface border border-publishing/20 rounded-sm p-6">
          <h3 className="text-sm text-publishing tracking-wider uppercase font-medium mb-2">
            Direct Purchase &amp; Support
          </h3>
          <p className="text-raven-dim text-sm leading-relaxed mb-4">
            Buy direct via Ko-fi — all purchases go directly to the author. Ko-fi
            also hosts exclusive content, early access, and digital editions.
          </p>
          <a
            href={kofiUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 text-sm text-publishing border border-publishing/40 hover:border-publishing rounded-sm px-4 py-2.5 transition-colors"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
              <path d="M23.881 8.948c-.773-4.085-4.859-4.593-4.859-4.593H.723c-.604 0-.679.798-.679.798s-.082 7.324-.022 11.822c.164 2.424 2.586 2.672 2.586 2.672s8.267-.023 11.966-.049c2.438-.426 2.683-2.566 2.658-3.734 4.352.24 7.422-2.831 6.649-6.916zm-11.062 3.511c-1.246 1.453-4.011 3.976-4.011 3.976s-.121.119-.31.023c-.076-.057-.108-.09-.108-.09-.443-.441-3.368-3.049-4.034-3.954-.709-.965-1.041-2.7-.091-3.71.951-1.01 3.005-1.086 4.363.407 0 0 1.565-1.782 3.468-.963 1.904.82 1.832 3.011.723 4.311zm6.173.478c-.928.116-1.682.028-1.682.028V7.284h1.77s1.971.551 1.971 2.638c0 1.913-.985 2.667-2.059 3.015z" />
            </svg>
            View on Ko-fi
          </a>
        </div>
      </div>

      <hr className="section-rule" />

      {/* Merchandise */}
      <div>
        <h2 className="text-xl font-light mb-2">Merchandise</h2>
        <p className="text-xs text-raven-muted tracking-wider uppercase mb-6">
          Redbubble &mdash; ConsultingMind
        </p>
        <p className="text-raven-dim text-sm leading-relaxed max-w-xl mb-6">
          Print-on-demand merchandise — art prints, apparel, stationery — associated
          with The Walking Shore and Ravenmoor projects. Ships worldwide.
        </p>
        <a
          href={REDBUBBLE_SHOP}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-2 text-sm text-publishing border border-publishing/40 hover:border-publishing rounded-sm px-4 py-2.5 transition-colors"
        >
          Visit ConsultingMind Shop &rarr;
        </a>
      </div>

      {/* Amazon disclosure */}
      <p className="mt-16 text-xs text-raven-muted border-t border-raven-border pt-6">
        Amazon links include the affiliate tag <code className="text-raven-muted font-mono">paulalfred-20</code>.
        As an Amazon Associate, Paul Alfred earns from qualifying purchases.
      </p>
    </div>
  );
}
