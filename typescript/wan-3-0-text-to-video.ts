// Wan 3.0 text-to-video: submit, wait, save the MP4.
// Set HOTAPI_WEBHOOK_URL to also deliver the result to webhook-server.ts.
import { randomUUID } from "node:crypto";
import { createWriteStream } from "node:fs";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import type { ReadableStream } from "node:stream/web";
import { HotAPI, TaskFailedError, TaskTimeoutError, getTaskUrl } from "hotapi-sdk";

const MODEL = "w3.0-spicy/text-to-video";
const INPUT = {
  prompt: "A red silk ribbon drifts through moonlight over still water",
  duration_seconds: 2, // 2-30
  resolution: "480p", // required: 480p, 720p, 1080p
  ratio: "16:9",
  generate_audio: true,
};
const webhookUrl = process.env.HOTAPI_WEBHOOK_URL || undefined;

// One stable key per business action. Rerun with the same JOB_ID to pick up
// the same task instead of paying for a second one.
const jobId = process.env.JOB_ID || `demo-${randomUUID()}`;
console.log(`JOB_ID=${jobId}`);

const client = new HotAPI(); // reads HOTAPI_API_KEY

try {
  const queued = await client.generate(MODEL, INPUT, { idempotencyKey: jobId, webhookUrl });
  console.log(`Task ${queued.id} ${queued.status}, estimated credits: ${queued.estimated_credits_cost}`);

  const task = await client.tasks.wait(queued.id, { timeoutMs: 1_800_000, pollIntervalMs: 5_000 });
  const url = getTaskUrl(task);
  if (!url) throw new Error(`Task ${task.id} returned no video URL`);

  // Result URLs are temporary, so keep your own copy.
  const response = await fetch(url);
  if (!response.ok || !response.body) throw new Error(`Download failed: HTTP ${response.status}`);
  await pipeline(
    Readable.fromWeb(response.body as ReadableStream),
    createWriteStream("wan-3-0-text-to-video.mp4"),
  );
  console.log("Saved wan-3-0-text-to-video.mp4");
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
