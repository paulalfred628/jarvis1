import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Ravenmoor Research",
  description:
    "Independent cross-disciplinary research. Late Pleistocene Catastrophe framework v0.1. Active Acoustic Inference. ORCID: 0009-0003-9051-8646.",
};

const ORCID = "0009-0003-9051-8646";

export default function ResearchPage() {
  return (
    <div className="max-w-5xl mx-auto px-4 pt-16 pb-20">
      {/* Header */}
      <div className="mb-12">
        <span className="text-xs text-research tracking-widest uppercase font-medium">
          Ravenmoor Research
        </span>
        <h1 className="text-3xl md:text-4xl font-light tracking-tight mt-3 mb-4">
          Independent Research
        </h1>
        <p className="text-raven-dim text-base leading-relaxed max-w-2xl">
          Cross-disciplinary independent research. Evidence-led. Currently operating
          across two distinct tracks — Late Pleistocene geoscience and acoustic
          inference methodologies.
        </p>
      </div>

      {/* ORCID */}
      <div className="flex items-center gap-3 mb-12">
        <div className="w-px h-8 bg-research/40" />
        <div>
          <p className="text-xs text-raven-muted tracking-wider uppercase">
            Researcher
          </p>
          <p className="text-sm text-raven-text">Paul Alfred Oldridge</p>
          <a
            href={`https://orcid.org/${ORCID}`}
            target="_blank"
            rel="noopener noreferrer"
            className="text-xs text-research hover:text-research/80 transition-colors font-mono"
          >
            ORCID: {ORCID}
          </a>
        </div>
      </div>

      <hr className="section-rule" />

      {/* Track 1: LPC */}
      <div className="mb-16">
        <div className="flex items-center gap-3 mb-6">
          <span className="w-2 h-2 rounded-full bg-research flex-shrink-0" />
          <h2 className="text-xl font-light">
            Late Pleistocene Catastrophe
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-12 mb-8">
          <div>
            <h3 className="text-sm font-medium text-raven-text mb-3">Framework</h3>
            <div className="prose-raven space-y-3">
              <p>
                An independent cross-disciplinary research framework examining the
                evidence for a significant geophysical or astronomical event at the
                Younger Dryas boundary (approximately 12,900 years BP) and its
                implications for our understanding of Pleistocene–Holocene
                transition dynamics.
              </p>
              <p>
                The framework synthesises stratigraphy, isotope records, cosmic
                marker distributions, archaeological discontinuities, and
                geomorphological evidence across multiple continents. It is
                structured to be testable against existing datasets and open to
                revision by counter-evidence.
              </p>
            </div>
          </div>
          <div>
            <h3 className="text-sm font-medium text-raven-text mb-3">Approach</h3>
            <div className="prose-raven space-y-3">
              <p>
                Independent research operating outside institutional structures
                carries specific obligations: transparency of method, precision
                about what the evidence does and does not support, and consistent
                engagement with mainstream scholarship rather than positioning
                against it.
              </p>
              <p>
                This framework is presented as a contribution to an ongoing
                evidentiary conversation, not as a settled conclusion. Falsifiability
                is built into the design.
              </p>
            </div>
          </div>
        </div>

        {/* Version status */}
        <div className="bg-raven-surface border border-research/20 rounded-sm p-5">
          <div className="flex flex-col sm:flex-row sm:items-center gap-4">
            <div className="flex-1">
              <p className="text-xs text-research tracking-wider uppercase font-medium mb-1">
                Framework v0.1
              </p>
              <p className="text-sm text-raven-dim">
                Circulated April 2026 to academic researchers globally for
                review and comment.
              </p>
            </div>
            <a
              href={`mailto:paulalfred628@gmail.com?subject=LPC Framework — Academic Enquiry`}
              className="flex-shrink-0 text-xs tracking-wider uppercase text-research border border-research/30 hover:border-research/70 rounded-sm px-3 py-2 transition-colors"
            >
              Academic Enquiries
            </a>
          </div>
        </div>
      </div>

      <hr className="section-rule" />

      {/* Track 2: AAI */}
      <div className="mb-16">
        <div className="flex items-center gap-3 mb-6">
          <span className="w-2 h-2 rounded-full bg-research/60 flex-shrink-0" />
          <h2 className="text-xl font-light">Active Acoustic Inference</h2>
          <span className="text-xs text-raven-muted border border-raven-border rounded-sm px-2 py-0.5">
            Separate track
          </span>
        </div>

        <div className="prose-raven space-y-3 max-w-2xl mb-6">
          <p>
            A distinct and parallel research track investigating the theoretical and
            practical basis for extracting structural or compositional information
            from materials and environments through active acoustic probing —
            without physical contact or intrusion.
          </p>
          <p>
            Applications under investigation include geological survey contexts,
            archaeological non-destructive assessment, and structural material
            characterisation. The track is at an earlier stage than the LPC
            framework and is not currently circulated for external review.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          {[
            { label: "Status", value: "Active — early stage" },
            { label: "Method", value: "Acoustic probing, signal analysis" },
            { label: "Applications", value: "Geology, archaeology, materials" },
          ].map((item) => (
            <div
              key={item.label}
              className="bg-raven-surface border border-raven-border rounded-sm p-4"
            >
              <p className="text-xs text-raven-muted tracking-wider uppercase mb-1">
                {item.label}
              </p>
              <p className="text-xs text-raven-dim">{item.value}</p>
            </div>
          ))}
        </div>
      </div>

      <hr className="section-rule" />

      {/* Research ethos */}
      <div className="max-w-2xl">
        <h2 className="text-lg font-medium mb-4">Research ethos</h2>
        <div className="prose-raven space-y-3">
          <p>
            Independent research is only as credible as its method. Every claim
            made under the Ravenmoor Research banner is sourced, qualified by
            confidence level, and open to revision. There is no institutional
            affiliation to protect and no commercial thesis to advance — only
            the question itself.
          </p>
          <p>
            Collaboration and critical engagement from qualified researchers and
            domain specialists is actively welcomed. Correspondence via the
            address below.
          </p>
        </div>
        <p className="mt-6 text-xs text-raven-muted">
          Research correspondence:{" "}
          <a
            href="mailto:paulalfred628@gmail.com"
            className="text-raven-dim hover:text-raven-text transition-colors underline underline-offset-2"
          >
            paulalfred628@gmail.com
          </a>
        </p>
      </div>
    </div>
  );
}
