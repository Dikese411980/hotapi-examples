"""Seedance 2.5 text-to-video: submit, wait, save the MP4."""

from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

import httpx
from hotapi import HotAPI, HotAPIError, TaskFailedError, TaskTimeoutError

MODEL = "seedance-2.5-spicy/text-to-video"
INPUT = {
    "prompt": "A paper boat drifts down a rain-soaked street at dusk, slow tracking shot",
    "duration_seconds": 4,  # 4-30
    "resolution": "480p",  # 480p, 720p, 1080p, 4k
    "ratio": "16:9",
    "generate_audio": True,
}


def main() -> None:
    # One stable key per business action. Rerun with the same JOB_ID to pick up
    # the same task instead of paying for a second one.
    job_id = os.environ.get("JOB_ID") or f"demo-{uuid.uuid4()}"
    print(f"JOB_ID={job_id}")

    with HotAPI() as client:  # reads HOTAPI_API_KEY
        try:
            task = client.generate(MODEL, INPUT, idempotency_key=job_id)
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

    # Result URLs are temporary, so keep your own copy.
    output = Path("seedance_2_5_text_to_video.mp4")
    with httpx.stream("GET", task.url, follow_redirects=True, timeout=120) as response:
        response.raise_for_status()
        with output.open("wb") as file:
            for chunk in response.iter_bytes():
                file.write(chunk)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
