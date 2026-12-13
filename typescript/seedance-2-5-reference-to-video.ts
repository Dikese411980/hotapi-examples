// Seedance 2.5 reference-to-video: keep a subject consistent from 1-30 images.
// Usage: node seedance-2-5-reference-to-video.ts <image path or https URL> [more images]
import { randomUUID } from "node:crypto";
import { createWriteStream } from "node:fs";
import { readFile } from "node:fs/promises";
import { basename, extname } from "node:path";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import type { ReadableStream } from "node:stream/web";
import { HotAPI, TaskFailedError, TaskTimeoutError, getTaskUrl } from "hotapi-sdk";

const MODEL = "seedance-2.5-spicy/reference-to-video";
const INPUT = {
  prompt: "The subject from the reference image turns toward the camera in soft window light",
  duration_seconds: 4, // 4-30
  resolution: "480p", // 480p, 720p, 1080p, 4k
  ratio: "16:9",
  generate_audio: true,
};
const CONTENT_TYPES: Record<string, string> = {
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".webp": "image/webp",
};

const images = process.argv.slice(2);
if (images.length < 1 || images.length > 30) {
  console.error("Pass 1-30 images, each side 300-6000 px (local paths or https URLs)");
  process.exit(1);
}

/** Pass HTTPS URLs through; upload local files and return a temporary URL. */
async function toUrl(image: string): Promise<string> {
  if (image.startsWith("https://")) return image;
  const contentType = CONTENT_TYPES[extname(image).toLowerCase()];
  if (!contentType) throw new Error(`Unsupported image type: ${image}`);
  const upload = await client.uploads.uploadBytes(await readFile(image), {
    filename: basename(image),
    contentType,
  });
  // Uploading again creates a new URL, which changes the request. To rerun with
  // the same JOB_ID, pass this URL instead of the local path.
  console.log(`Uploaded ${image} -> ${upload.url}`);
  return upload.url;
}

// One stable key per business action. Rerun with the same JOB_ID to pick up
// the same task instead of paying for a second one.
const jobId = process.env.JOB_ID || `demo-${randomUUID()}`;
console.log(`JOB_ID=${jobId}`);

const client = new HotAPI(); // reads HOTAPI_API_KEY

try {
  const reference_image_urls = await Promise.all(images.map(toUrl));
  const queued = await client.generate(MODEL, { ...INPUT, reference_image_urls }, { idempotencyKey: jobId });
  console.log(`Task ${queued.id} ${queued.status}, estimated credits: ${queued.estimated_credits_cost}`);

  const task = await client.tasks.wait(queued.id, { timeoutMs: 1_800_000, pollIntervalMs: 5_000 });
  const url = getTaskUrl(task);
  if (!url) throw new Error(`Task ${task.id} returned no video URL`);

  // Result URLs are temporary, so keep your own copy.
  const response = await fetch(url);
  if (!response.ok || !response.body) throw new Error(`Download failed: HTTP ${response.status}`);
  await pipeline(
    Readable.fromWeb(response.body as ReadableStream),
    createWriteStream("seedance-2-5-reference-to-video.mp4"),
  );
  console.log("Saved seedance-2-5-reference-to-video.mp4");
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
