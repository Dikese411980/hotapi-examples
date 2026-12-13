// Verify HotAPI webhooks, store each event once, then acknowledge.
// Run: node webhook-server.ts
import { createServer } from "node:http";
import { DatabaseSync } from "node:sqlite";
import { WebhookSignatureError, getWebhookDedupeKey, parseWebhookEvent } from "hotapi-sdk";

const SECRET = process.env.HOTAPI_WEBHOOK_SECRET; // whsec_... from Dashboard > Webhooks
if (!SECRET) throw new Error("Set HOTAPI_WEBHOOK_SECRET");
const PORT = Number(process.env.PORT || 8000);

const db = new DatabaseSync(process.env.WEBHOOK_DB || "webhook_events.db");
db.exec("CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, body BLOB NOT NULL)");
const insert = db.prepare("INSERT OR IGNORE INTO events (id, body) VALUES (?, ?)");

createServer(async (req, res) => {
  const reply = (status: number, body: object) => {
    res.writeHead(status, { "content-type": "application/json" }).end(JSON.stringify(body));
  };
  if (req.method !== "POST" || req.url !== "/hooks/hotapi") {
    return reply(404, { error: "not found" });
  }

  try {
    // Verify the raw bytes. Parsing and re-serializing JSON breaks the signature.
    const chunks: Buffer[] = [];
    for await (const chunk of req) chunks.push(chunk as Buffer);
    const rawBody = Buffer.concat(chunks);
    const event = await parseWebhookEvent(rawBody, req.headers, SECRET);

    // Deliveries can repeat. The primary key stores each event once, and a repeat
    // still gets a 2xx so that HotAPI stops retrying.
    const isNew = insert.run(getWebhookDedupeKey(event), rawBody).changes;
    console.log(`${event.event} ${event.data.id} ${isNew ? "stored" : "duplicate"}`);

    // Reply within 10 seconds. Process stored events in a separate worker.
    reply(200, { ok: true });
  } catch (err) {
    if (err instanceof WebhookSignatureError) return reply(401, { error: "invalid signature" });
    console.error(err);
    reply(500, { error: "internal error" }); // HotAPI retries non-2xx responses
  }
}).listen(PORT, () => console.log(`Listening on :${PORT}`));
