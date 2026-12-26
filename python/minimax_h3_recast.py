"""MiniMax H3 Recast: replace 1-3 characters in a source video while preserving background and audio.

Usage: python minimax_h3_recast.py <driving_video_url> <character_image_url_or_path>
"""

from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

import httpx
from hotapi import HotAPI, HotAPIError, TaskFailedError, TaskTimeoutError

MODEL = "minimax-h3-recast-spicy"
WEBHOOK_URL = os.environ.get("HOTAPI_WEBHOOK_URL") or None


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit("Usage: python minimax_h3_recast.py <driving_video_url> <character_image_url_or_path>")

    video_url = sys.argv[1]
    char_arg = sys.argv[2]
    job_id = os.environ.get("JOB_ID") or f"demo-{uuid.uuid4()}"
    print(f"JOB_ID={job_id}")

    with HotAPI() as client:  # reads HOTAPI_API_KEY
        try:
            ref_url = char_arg if char_arg.startswith(("http://", "https://")) else client.uploads.create(char_arg).url
            payload = {
                "video_url": video_url,
                "reference_image_urls": [ref_url],
                "mode": "normal",  # normal ($0.02/s, 1 char) or planner ($0.10/s, 1-3 chars)
            }
            task = client.generate(MODEL, payload, idempotency_key=job_id, webhook_url=WEBHOOK_URL)
            print(f"Task {task.id} {task.status}, estimated credits: {task.estimated_credits_cost}")
            task = client.tasks.wait(task.id, timeout=1800, poll_interval=5)
        except TaskTimeoutError as err:
            sys.exit(f"Task {err.task_id} is still running. Rerun with JOB_ID={job_id}")
        except TaskFailedError as err:
            sys.exit(f"Task {err.task.id} {err.task_status}: {err.message}")
        except HotAPIError as err:
            sys.exit(f"{type(err).__name__}: {err.message} (request_id={err.request_id})")

    if not task.url:
        sys.exit(f"Task {task.id} returned no video URL")

    output = Path("minimax_h3_recast.mp4")
    with httpx.stream("GET", task.url, follow_redirects=True, timeout=120) as response:
        response.raise_for_status()
        with output.open("wb") as file:
            for chunk in response.iter_bytes():
                file.write(chunk)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
