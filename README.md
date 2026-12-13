# HotAPI examples

Official runnable examples for [HotAPI](https://hotapi.ai/en), an API for image, video, audio, and chat models. Each file is self-contained and uses the official [Python](https://pypi.org/project/hotapi/) or [TypeScript](https://www.npmjs.com/package/hotapi-sdk) SDK.

| Example | Python | TypeScript | Model page |
| --- | --- | --- | --- |
| Seedance 2.5 text-to-video | [`seedance_2_5_text_to_video.py`](python/seedance_2_5_text_to_video.py) | [`seedance-2-5-text-to-video.ts`](typescript/seedance-2-5-text-to-video.ts) | [Seedance 2.5](https://hotapi.ai/en/models/seedance-2.5-spicy) |
| Seedance 2.5 reference-to-video | [`seedance_2_5_reference_to_video.py`](python/seedance_2_5_reference_to_video.py) | [`seedance-2-5-reference-to-video.ts`](typescript/seedance-2-5-reference-to-video.ts) | [Seedance 2.5](https://hotapi.ai/en/models/seedance-2.5-spicy) |
| Wan 3.0 text-to-video | [`wan_3_0_text_to_video.py`](python/wan_3_0_text_to_video.py) | [`wan-3-0-text-to-video.ts`](typescript/wan-3-0-text-to-video.ts) | [Wan 3.0](https://hotapi.ai/en/models/w3.0-spicy) |
| Verified webhook receiver | [`webhook_server.py`](python/webhook_server.py) | [`webhook-server.ts`](typescript/webhook-server.ts) | [Webhooks guide](https://hotapi.ai/en/docs/guides/webhooks) |

## Run

Create an API key in the [dashboard](https://hotapi.ai/en/dashboard) and export it. Keep it on your server, never in browser code.

```bash
export HOTAPI_API_KEY="hk_live_..."
```

**Python 3.10+**

```bash
cd python
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python seedance_2_5_text_to_video.py
python seedance_2_5_reference_to_video.py ./person.png
python wan_3_0_text_to_video.py
```

**Node.js 22.18+** (runs TypeScript directly, no build step)

```bash
cd typescript
npm install

node seedance-2-5-text-to-video.ts
node seedance-2-5-reference-to-video.ts ./person.png
node wan-3-0-text-to-video.ts
```

Each run spends credits. The defaults use the shortest duration and lowest resolution; see [pricing](https://hotapi.ai/en/pricing) before raising them. The script prints the estimated credits after it submits, then saves an MP4 in the current directory.

## Resume without paying twice

Each script prints a `JOB_ID` and sends it as the `Idempotency-Key`. If the script stops early, rerun it with the same ID and input to pick up the same task:

```bash
JOB_ID=demo-1234 python wan_3_0_text_to_video.py
```

In your app, derive this key from your own record, such as an order or render ID. A task that failed keeps its result, so use a new ID to try again.

## Receive webhooks

1. Copy your signing secret from **Dashboard → Webhooks** and start a receiver on port 8000:

   ```bash
   export HOTAPI_WEBHOOK_SECRET="whsec_..."
   uvicorn webhook_server:app --port 8000   # in python/
   node webhook-server.ts                   # or in typescript/
   ```

2. Expose port 8000 through a public HTTPS tunnel, then submit a task from another terminal:

   ```bash
   HOTAPI_WEBHOOK_URL="https://your-tunnel.example.com/hooks/hotapi" python wan_3_0_text_to_video.py
   ```

The receiver verifies the signature on the raw body, stores each event once in SQLite, and acknowledges repeated deliveries.

## Tests

CI runs every example against a local mock that validates each request with the live [OpenAPI schema](https://api.hotapi.ai/docs/json). It uses no API key and spends no credits.

```bash
pip install -r tests/requirements.txt
npm ci --prefix typescript
pytest
```

## More

[Documentation](https://hotapi.ai/en/docs/getting-started) · [All models](https://hotapi.ai/en/models) · [Agent skills](https://github.com/Dikese411980/hotapi-skill) · [MIT license](LICENSE)
