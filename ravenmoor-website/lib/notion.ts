import { Client } from "@notionhq/client";
import type { PageObjectResponse } from "@notionhq/client/build/src/api-endpoints";

let _client: Client | null = null;

function getClient(): Client {
  if (!_client) {
    if (!process.env.NOTION_API_KEY) {
      throw new Error("NOTION_API_KEY is not set");
    }
    _client = new Client({ auth: process.env.NOTION_API_KEY });
  }
  return _client;
}

export interface NotionPage {
  id: string;
  title: string;
  slug?: string;
  published: boolean;
  createdAt: string;
  summary?: string;
}

function extractTitle(page: PageObjectResponse): string {
  const props = page.properties;
  for (const key of ["Name", "Title", "title"]) {
    const prop = props[key];
    if (prop?.type === "title") {
      return prop.title.map((t) => t.plain_text).join("") || "Untitled";
    }
  }
  return "Untitled";
}

function extractRichText(
  page: PageObjectResponse,
  key: string
): string | undefined {
  const prop = page.properties[key];
  if (prop?.type === "rich_text") {
    return prop.rich_text.map((t) => t.plain_text).join("") || undefined;
  }
}

function extractCheckbox(page: PageObjectResponse, key: string): boolean {
  const prop = page.properties[key];
  if (prop?.type === "checkbox") return prop.checkbox;
  return true;
}

export async function getResearchPages(): Promise<NotionPage[]> {
  const dbId = process.env.NOTION_RESEARCH_DB_ID;
  if (!dbId) return [];

  try {
    const client = getClient();
    const res = await client.databases.query({
      database_id: dbId,
      filter: { property: "Published", checkbox: { equals: true } },
      sorts: [{ timestamp: "created_time", direction: "descending" }],
    });

    return res.results
      .filter((p): p is PageObjectResponse => p.object === "page")
      .map((p) => ({
        id: p.id,
        title: extractTitle(p),
        slug: extractRichText(p, "Slug"),
        published: extractCheckbox(p, "Published"),
        createdAt: p.created_time,
        summary: extractRichText(p, "Summary"),
      }));
  } catch (err) {
    console.error("Notion research fetch failed:", err);
    return [];
  }
}

export async function getEducationPages(): Promise<NotionPage[]> {
  const dbId = process.env.NOTION_EDUCATION_DB_ID;
  if (!dbId) return [];

  try {
    const client = getClient();
    const res = await client.databases.query({
      database_id: dbId,
      filter: { property: "Published", checkbox: { equals: true } },
      sorts: [{ property: "Order", direction: "ascending" }],
    });

    return res.results
      .filter((p): p is PageObjectResponse => p.object === "page")
      .map((p) => ({
        id: p.id,
        title: extractTitle(p),
        slug: extractRichText(p, "Slug"),
        published: extractCheckbox(p, "Published"),
        createdAt: p.created_time,
        summary: extractRichText(p, "Summary"),
      }));
  } catch (err) {
    console.error("Notion education fetch failed:", err);
    return [];
  }
}
