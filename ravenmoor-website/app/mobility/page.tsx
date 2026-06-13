import type { Metadata } from "next";
import ContactForm from "@/components/ContactForm";

export const metadata: Metadata = {
  title: "Ravenmoor Mobility",
  description:
    "The only 24V solar charging kit for mobility scooters on the market. UK Registered Design No. 6529883. 60W flexible ETFE panel, MPPT controller. Licensing enquiries welcome.",
};

export default function MobilityPage() {
  return (
    <div className="max-w-5xl mx-auto px-4 pt-16 pb-20">
      {/* Header */}
      <div className="mb-12">
        <span className="text-xs text-mobility tracking-widest uppercase font-medium">
          Ravenmoor Mobility
        </span>
        <h1 className="text-3xl md:text-4xl font-light tracking-tight mt-3 mb-4">
          24V Solar Charging Kit
          <br />
          <span className="text-mobility">for Mobility Scooters</span>
        </h1>
        <p className="text-raven-dim text-base leading-relaxed max-w-2xl">
          The only dedicated 24V solar charging kit on the market. Designed for
          mobility scooter users who want independence from the mains — discreet,
          lightweight, and genuinely useful.
        </p>
      </div>

      {/* Key facts grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-12">
        {[
          { label: "Registered Design", value: "No. 6529883" },
          { label: "Filed", value: "1 June 2026" },
          { label: "Panel", value: "60W ETFE" },
          { label: "Target Retail", value: "£125" },
        ].map((item) => (
          <div
            key={item.label}
            className="bg-raven-surface border border-raven-border rounded-sm p-4"
          >
            <p className="text-xs text-raven-muted tracking-wider uppercase mb-1">
              {item.label}
            </p>
            <p className="text-sm text-raven-text font-medium">{item.value}</p>
          </div>
        ))}
      </div>

      <hr className="section-rule" />

      {/* Product detail */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-12 mb-16">
        <div>
          <h2 className="text-lg font-medium mb-4">What it is</h2>
          <div className="prose-raven space-y-3">
            <p>
              A complete, plug-and-play solar charging system engineered specifically
              for 24V mobility scooter battery packs. The kit pairs a 60W flexible
              ETFE panel — thin, lightweight, UV-resistant — with an MPPT charge
              controller optimised for the voltage range and charge profile of
              lead-acid and lithium mobility batteries.
            </p>
            <p>
              It sits on the scooter canopy or basket panel, connects via the standard
              charging port, and works without user intervention. Designed for full-day
              outdoor use: care homes, day trips, market visits, rural users without
              easy mains access.
            </p>
          </div>
        </div>

        <div>
          <h2 className="text-lg font-medium mb-4">Why it matters</h2>
          <div className="prose-raven space-y-3">
            <p>
              No comparable 24V-specific kit exists on the market. Generic solar
              controllers are either rated for 12V or designed for caravans and boats —
              wrong voltage, wrong form factor, no mobility-specific mounting.
            </p>
            <p>
              The market is underserved and growing. UK mobility scooter ownership
              exceeds 350,000 units. Range anxiety and mains dependency are persistent
              user complaints. This addresses both.
            </p>
          </div>
        </div>
      </div>

      {/* Business model */}
      <div className="bg-raven-surface border border-mobility/20 rounded-sm p-6 mb-16">
        <h2 className="text-sm text-mobility tracking-wider uppercase font-medium mb-3">
          Business Model — Licensing
        </h2>
        <p className="text-raven-dim text-sm leading-relaxed max-w-2xl">
          Ravenmoor Mobility does not manufacture. The registered design and any
          associated IP are available for licensing to established mobility scooter
          brands and distributors. Target partners are UK and European distributors
          with existing supply chains and retail relationships. Enquiries from OEMs,
          white-label manufacturers, and retail groups are welcome.
        </p>
      </div>

      <hr className="section-rule" />

      {/* Contact / licensing form */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-12">
        <div>
          <h2 className="text-lg font-medium mb-3">Licensing Enquiries</h2>
          <p className="text-raven-dim text-sm leading-relaxed mb-6">
            If you represent a mobility scooter brand, distributor, or manufacturer
            and would like to discuss licensing terms or a commercial arrangement,
            use the form or email directly.
          </p>
          <p className="text-xs text-raven-muted">
            Direct:{" "}
            <a
              href="mailto:paulalfred628@gmail.com"
              className="text-raven-dim hover:text-raven-text transition-colors underline underline-offset-2"
            >
              paulalfred628@gmail.com
            </a>
          </p>
        </div>

        <ContactForm
          subject="Mobility Licensing Enquiry"
          accentClass="border-mobility/30 focus:border-mobility/60"
          buttonLabel="Send Licensing Enquiry"
          fields={[
            {
              name: "name",
              label: "Name",
              type: "text",
              required: true,
              placeholder: "Your name",
            },
            {
              name: "company",
              label: "Company / Organisation",
              type: "text",
              required: true,
              placeholder: "Company name",
            },
            {
              name: "email",
              label: "Email",
              type: "email",
              required: true,
              placeholder: "your@company.com",
            },
            {
              name: "type",
              label: "Enquiry type",
              type: "select",
              required: true,
              options: [
                "Licensing",
                "White-label manufacturing",
                "Distribution partnership",
                "Retail",
                "Other",
              ],
            },
            {
              name: "message",
              label: "Message",
              type: "textarea",
              required: true,
              placeholder: "Outline your interest and context",
            },
          ]}
        />
      </div>

      {/* IP notice */}
      <p className="mt-12 text-xs text-raven-muted border-t border-raven-border pt-6">
        UK Registered Design No. 6529883 filed 1 June 2026. All rights reserved.
        Unauthorised reproduction or manufacture of the registered design is
        prohibited.
      </p>
    </div>
  );
}
