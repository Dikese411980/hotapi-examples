// FlashVSR video upscaling (720p/1080p/2k/4k, preserves audio): submit, wait, save MP4.
// Usage: node flashvsr-upscale.ts <video_url>
import { randomUUID } from "node:crypto";
import { createWriteStream } from "node:fs";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import type { ReadableStream } from "node:stream/web";
import { HotAPI, TaskFailedError, TaskTimeoutError, getTaskUrl } from "hotapi-sdk";

const MODEL = "flashvsr-spicy";
const videoUrl = process.argv[2];
if (!videoUrl) {
  console.error("Usage: node flashvsr-upscale.ts <video_url>");
  process.exit(1);
}

const webhookUrl = process.env.HOTAPI_WEBHOOK_URL || undefined;
const jobId = process.env.JOB_ID || `demo-${randomUUID()}`;
console.log(`JOB_ID=${jobId}`);

const client = new HotAPI(); // reads HOTAPI_API_KEY

try {
  const queued = await client.generate(
    MODEL,
    {
      video_url: videoUrl,
      resolution: "1080p", // 720p, 1080p, 2k, or 4k
    },
    { idempotencyKey: jobId, webhookUrl },
  );
  console.log(`Task ${queued.id} ${queued.status}, estimated credits: ${queued.estimated_credits_cost}`);

  const task = await client.tasks.wait(queued.id, { timeoutMs: 1_800_000, pollIntervalMs: 5_000 });
  const url = getTaskUrl(task);
  if (!url) throw new Error(`Task ${task.id} returned no video URL`);

  const response = await fetch(url);
  if (!response.ok || !response.body) throw new Error(`Download failed: HTTP ${response.status}`);
  await pipeline(
    Readable.fromWeb(response.body as ReadableStream),
    createWriteStream("flashvsr-upscale.mp4"),
  );
  console.log("Saved flashvsr-upscale.mp4");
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
