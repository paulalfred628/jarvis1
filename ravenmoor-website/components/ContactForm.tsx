"use client";

import { useState } from "react";

interface ContactFormProps {
  subject?: string;
  accentClass?: string;
  buttonLabel?: string;
  fields?: Array<{
    name: string;
    label: string;
    type: "text" | "email" | "textarea" | "select";
    options?: string[];
    required?: boolean;
    placeholder?: string;
  }>;
}

export default function ContactForm({
  subject = "Ravenmoor Enquiry",
  accentClass = "border-white/20 focus:border-white/50",
  buttonLabel = "Send Enquiry",
  fields = [],
}: ContactFormProps) {
  const [status, setStatus] = useState<"idle" | "sending" | "sent" | "error">(
    "idle"
  );
  const [values, setValues] = useState<Record<string, string>>({});

  const defaultFields = [
    {
      name: "name",
      label: "Name",
      type: "text" as const,
      required: true,
      placeholder: "Your name",
    },
    {
      name: "email",
      label: "Email",
      type: "email" as const,
      required: true,
      placeholder: "your@email.com",
    },
    {
      name: "message",
      label: "Message",
      type: "textarea" as const,
      required: true,
      placeholder: "Tell us about your enquiry",
    },
  ];

  const allFields = fields.length > 0 ? fields : defaultFields;

  const handleChange = (
    e: React.ChangeEvent<
      HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement
    >
  ) => {
    setValues((v) => ({ ...v, [e.target.name]: e.target.value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatus("sending");

    try {
      const res = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ subject, ...values }),
      });

      if (res.ok) {
        setStatus("sent");
      } else {
        setStatus("error");
      }
    } catch {
      setStatus("error");
    }
  };

  if (status === "sent") {
    return (
      <div className="border border-raven-border rounded-sm p-6 text-center">
        <p className="text-raven-dim text-sm">
          Message received. We&apos;ll be in touch.
        </p>
      </div>
    );
  }

  const inputBase = `w-full bg-raven-bg border rounded-sm px-3 py-2.5 text-sm text-raven-text placeholder:text-raven-muted outline-none transition-colors ${accentClass}`;

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {allFields.map((field) => (
        <div key={field.name}>
          <label className="block text-xs text-raven-dim tracking-wider uppercase mb-1.5">
            {field.label}
            {field.required && <span className="text-raven-muted ml-1">*</span>}
          </label>
          {field.type === "textarea" ? (
            <textarea
              name={field.name}
              required={field.required}
              placeholder={field.placeholder}
              rows={5}
              onChange={handleChange}
              className={`${inputBase} resize-none`}
            />
          ) : field.type === "select" ? (
            <select
              name={field.name}
              required={field.required}
              onChange={handleChange}
              className={`${inputBase}`}
            >
              <option value="">Select...</option>
              {field.options?.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          ) : (
            <input
              type={field.type}
              name={field.name}
              required={field.required}
              placeholder={field.placeholder}
              onChange={handleChange}
              className={inputBase}
            />
          )}
        </div>
      ))}

      {status === "error" && (
        <p className="text-xs text-red-400">
          Something went wrong. Email us directly at paulalfred628@gmail.com
        </p>
      )}

      <button
        type="submit"
        disabled={status === "sending"}
        className="w-full py-3 text-xs tracking-widest uppercase font-medium border border-raven-border hover:border-raven-muted bg-transparent text-raven-dim hover:text-raven-text transition-all disabled:opacity-50 rounded-sm"
      >
        {status === "sending" ? "Sending..." : buttonLabel}
      </button>
    </form>
  );
}
