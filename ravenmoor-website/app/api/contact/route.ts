import { NextRequest, NextResponse } from "next/server";
import { sendContactEmail } from "@/lib/mailer";

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();

    const { subject, email, name, ...rest } = body;

    if (!email || !name) {
      return NextResponse.json({ error: "Missing required fields" }, { status: 400 });
    }

    const lines = Object.entries(rest)
      .filter(([k]) => k !== "subject")
      .map(([k, v]) => `${k.charAt(0).toUpperCase() + k.slice(1)}: ${v}`)
      .join("\n");

    const emailBody = `From: ${name} <${email}>\n\n${lines}`;

    if (!process.env.GMAIL_USER || !process.env.GMAIL_APP_PASSWORD) {
      console.log("Email not configured. Would have sent:", { subject, emailBody });
      return NextResponse.json({ ok: true });
    }

    await sendContactEmail({ subject: subject ?? "Enquiry", from: email, body: emailBody });

    return NextResponse.json({ ok: true });
  } catch (err) {
    console.error("Contact form error:", err);
    return NextResponse.json({ error: "Failed to send" }, { status: 500 });
  }
}
