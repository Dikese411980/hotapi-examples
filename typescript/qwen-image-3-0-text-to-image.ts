// Qwen Image 3.0 text-to-image (custom width*height dimensions): submit, wait, save PNG.
// Set HOTAPI_WEBHOOK_URL to also deliver the result to webhook-server.ts.
import { randomUUID } from "node:crypto";
import { createWriteStream } from "node:fs";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import type { ReadableStream } from "node:stream/web";
import { HotAPI, TaskFailedError, TaskTimeoutError, getTaskUrl } from "hotapi-sdk";

const MODEL = "qwen-image-3.0-spicy/text-to-image";
const INPUT = {
  prompt: "Architectural courtyard with travertine stone arches and soft afternoon shadows",
  size: "1024*1024", // width*height, 512*512 to 2048*2048
  n: 1,              // 1-6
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
    createWriteStream("qwen-image-3-0-text-to-image.png"),
  );
  console.log("Saved qwen-image-3-0-text-to-image.png");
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
