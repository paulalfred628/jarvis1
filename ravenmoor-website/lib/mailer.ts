import nodemailer from "nodemailer";

export function createTransport() {
  return nodemailer.createTransport({
    service: "gmail",
    auth: {
      user: process.env.GMAIL_USER,
      pass: process.env.GMAIL_APP_PASSWORD,
    },
  });
}

export async function sendContactEmail(data: {
  subject: string;
  from: string;
  body: string;
}) {
  const transporter = createTransport();

  await transporter.sendMail({
    from: `"Ravenmoor Website" <${process.env.GMAIL_USER}>`,
    to: "paulalfred628@gmail.com",
    replyTo: data.from,
    subject: `[Ravenmoor] ${data.subject}`,
    text: data.body,
    html: `<pre style="font-family:sans-serif;white-space:pre-wrap">${data.body}</pre>`,
  });
}
