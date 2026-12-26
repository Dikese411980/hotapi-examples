// MiniMax H3 Recast: replace 1-3 characters in a source video while preserving background and audio.
// Usage: node minimax-h3-recast.ts <driving_video_url> <character_image_url_or_path>
import { randomUUID } from "node:crypto";
import { createWriteStream } from "node:fs";
import { readFile } from "node:fs/promises";
import { basename, extname } from "node:path";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import type { ReadableStream } from "node:stream/web";
import { HotAPI, TaskFailedError, TaskTimeoutError, getTaskUrl } from "hotapi-sdk";

const MODEL = "minimax-h3-recast-spicy";
const CONTENT_TYPES: Record<string, string> = {
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".webp": "image/webp",
};
const [videoUrl, charArg] = process.argv.slice(2);
if (!videoUrl || !charArg) {
  console.error("Usage: node minimax-h3-recast.ts <driving_video_url> <character_image_url_or_path>");
  process.exit(1);
}

const webhookUrl = process.env.HOTAPI_WEBHOOK_URL || undefined;
const jobId = process.env.JOB_ID || `demo-${randomUUID()}`;
console.log(`JOB_ID=${jobId}`);

const client = new HotAPI(); // reads HOTAPI_API_KEY

async function toImageUrl(source: string): Promise<string> {
  if (/^https?:\/\//.test(source)) return source;
  const contentType = CONTENT_TYPES[extname(source).toLowerCase()];
  if (!contentType) throw new Error(`Unsupported image type: ${source}`);
  const upload = await client.uploads.uploadBytes(await readFile(source), {
    filename: basename(source),
    contentType,
  });
  return upload.url;
}

try {
  const refUrl = await toImageUrl(charArg);
  const queued = await client.generate(
    MODEL,
    {
      video_url: videoUrl,
      reference_image_urls: [refUrl],
      mode: "normal", // normal ($0.02/s, 1 char) or planner ($0.10/s, 1-3 chars)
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
    createWriteStream("minimax-h3-recast.mp4"),
  );
  console.log("Saved minimax-h3-recast.mp4");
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
