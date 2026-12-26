"""Qwen Image 3.0 text-to-image (custom width*height dimensions): submit, wait, save PNG.

Set HOTAPI_WEBHOOK_URL to also deliver the result to webhook_server.py.
"""

from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

import httpx
from hotapi import HotAPI, HotAPIError, TaskFailedError, TaskTimeoutError

MODEL = "qwen-image-3.0-spicy/text-to-image"
INPUT = {
    "prompt": "Architectural courtyard with travertine stone arches and soft afternoon shadows",
    "size": "1024*1024",  # width*height, 512*512 to 2048*2048
    "n": 1,               # 1-6
}
WEBHOOK_URL = os.environ.get("HOTAPI_WEBHOOK_URL") or None


def main() -> None:
    job_id = os.environ.get("JOB_ID") or f"demo-{uuid.uuid4()}"
    print(f"JOB_ID={job_id}")

    with HotAPI() as client:  # reads HOTAPI_API_KEY
        try:
            task = client.generate(MODEL, INPUT, idempotency_key=job_id, webhook_url=WEBHOOK_URL)
            print(f"Task {task.id} {task.status}, estimated credits: {task.estimated_credits_cost}")
            task = client.tasks.wait(task.id, timeout=600, poll_interval=3)
        except TaskTimeoutError as err:
            sys.exit(f"Task {err.task_id} is still running. Rerun with JOB_ID={job_id}")
        except TaskFailedError as err:
            sys.exit(f"Task {err.task.id} {err.task_status}: {err.message}")
        except HotAPIError as err:
            sys.exit(f"{type(err).__name__}: {err.message} (request_id={err.request_id})")

    if not task.url:
        sys.exit(f"Task {task.id} returned no image URL")

    output = Path("qwen_image_3_0_text_to_image.png")
    with httpx.stream("GET", task.url, follow_redirects=True, timeout=120) as response:
        response.raise_for_status()
        with output.open("wb") as file:
            for chunk in response.iter_bytes():
                file.write(chunk)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
