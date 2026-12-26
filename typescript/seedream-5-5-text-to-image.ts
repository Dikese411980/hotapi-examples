// Seedream 5.5 text-to-image (supports native transparent RGBA PNG): submit, wait, save PNG.
// Set HOTAPI_WEBHOOK_URL to also deliver the result to webhook-server.ts.
import { randomUUID } from "node:crypto";
import { createWriteStream } from "node:fs";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import type { ReadableStream } from "node:stream/web";
import { HotAPI, TaskFailedError, TaskTimeoutError, getTaskUrl } from "hotapi-sdk";

const MODEL = "seedream-5.5-spicy/text-to-image";
const INPUT = {
  prompt: "Minimalist studio photograph of a glass prism refracting warm sunlight on a dark slate desk",
  size: "1.5K",          // 1K, 1.5K ($0.035), 2K ($0.06), 4K ($0.13)
  aspect_ratio: "16:9",
  output_format: "png",  // png or jpeg
  background: "auto",    // auto or transparent (requires output_format: "png")
};
const webhookUrl = process.env.HOTAPI_WEBHOOK_URL || undefined;
const jobId = process.env.JOB_ID || `demo-${randomUUID()}`;
console.log(`JOB_ID=${jobId}`);

const client = new HotAPI(); // reads HOTAPI_API_KEY

try {
  const queued = await client.generate(MODEL, INPUT, { idempotencyKey: jobId, webhookUrl });
  console.log(`Task ${queued.id} ${queued.status}, estimated credits: ${queued.estimated_credits_cost}`);

  const task = await client.tasks.wait(queued.id, { timeoutMs: 600_000, pollIntervalMs: 3_000 });
  const url = getTaskUrl(task);
  if (!url) throw new Error(`Task ${task.id} returned no image URL`);

  const response = await fetch(url);
  if (!response.ok || !response.body) throw new Error(`Download failed: HTTP ${response.status}`);
  await pipeline(
    Readable.fromWeb(response.body as ReadableStream),
    createWriteStream("seedream-5-5-text-to-image.png"),
  );
  console.log("Saved seedream-5-5-text-to-image.png");
} catch (err) {
  if (err instanceof TaskTimeoutError) {
    console.error(`Task ${err.taskId} is still running. Rerun with JOB_ID=${jobId}`);
  } else if (err instanceof TaskFailedError) {
    console.error(`Task ${err.taskId} ${err.taskStatus}: ${err.message}`);
  } else {
    console.error(err);
  }
  process.exitCode = 1;
}
