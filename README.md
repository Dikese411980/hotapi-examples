# HotAPI Examples

**Uncensored / relaxed-moderation AI video, image, audio & chat API** — no arbitrary moderation layer (strict 18+, no-CSAM, and no-NCII red lines only).

Official runnable Python and TypeScript examples for [HotAPI](https://hotapi.ai/en), featuring **Seedance 2.6 / 2.6 Flash**, **Wan 3.0**, **HappyWan Unrestricted**, **MiniMax H3 Recast**, **Seedream 5.5**, **Qwen Image 3.0**, **FlashVSR**, and **HMAC-SHA256 verified webhooks**.

- **Pay-as-you-go from $10** (`1,000 credits = $1.00`, no subscription)
- **Payment rails:** USDT (0% fee) + Card, Apple Pay, Google Pay
- **100% auto-refund** on failed or rejected tasks
- **Production reliability:** `Idempotency-Key`, HMAC `HotAPI-Signature` webhooks, `24h` upload / `7d` output retention

## Flagship Examples & Live Pricing (`1,000 credits = $1.00`)

| Model | Python (`hotapi`) | TypeScript (`hotapi-sdk`) | Live Price Summary | Model Page |
| --- | --- | --- | --- | --- |
| **Seedance 2.6** text-to-video | [`seedance_2_6_text_to_video.py`](python/seedance_2_6_text_to_video.py) | [`seedance-2-6-text-to-video.ts`](typescript/seedance-2-6-text-to-video.ts) | `$0.51/s` (720p) · `$1.25/s` (1080p) · `$2.03/s` (4K) | [seedance-2.6-spicy](https://hotapi.ai/en/models/seedance-2.6-spicy) |
| **Seedance 2.6 Flash** text-to-video | [`seedance_2_6_flash_text_to_video.py`](python/seedance_2_6_flash_text_to_video.py) | [`seedance-2-6-flash-text-to-video.ts`](typescript/seedance-2-6-flash-text-to-video.ts) | `$0.08/s` (480p) · `$0.164/s` (720p) · `$0.33/s` (1080p) | [seedance-2.6-flash-spicy](https://hotapi.ai/en/models/seedance-2.6-flash-spicy) |
| **Wan 3.0** text-to-video | [`wan_3_0_text_to_video.py`](python/wan_3_0_text_to_video.py) | [`wan-3-0-text-to-video.ts`](typescript/wan-3-0-text-to-video.ts) | `$0.075/s` (480p) · `$0.15/s` (720p) · `$0.30/s` (1080p) | [w3.0-spicy](https://hotapi.ai/en/models/w3.0-spicy) |
| **HappyWan Unrestricted** text-to-video | [`happywan_unrestricted_text_to_video.py`](python/happywan_unrestricted_text_to_video.py) | [`happywan-unrestricted-text-to-video.ts`](typescript/happywan-unrestricted-text-to-video.ts) | `$0.106/s` (480p) · `$0.212/s` (720p) · `$0.424/s` (1080p) | [happywan-unrestricted-spicy](https://hotapi.ai/en/models/happywan-unrestricted-spicy) |
| **MiniMax H3 Recast** character swap | [`minimax_h3_recast.py`](python/minimax_h3_recast.py) | [`minimax-h3-recast.ts`](typescript/minimax-h3-recast.ts) | `$0.02/s` normal (1 char) · `$0.10/s` planner (1–3 chars) | [minimax-h3-recast-spicy](https://hotapi.ai/en/models/minimax-h3-recast-spicy) |
| **Seedream 5.5** text-to-image | [`seedream_5_5_text_to_image.py`](python/seedream_5_5_text_to_image.py) | [`seedream-5-5-text-to-image.ts`](typescript/seedream-5-5-text-to-image.ts) | `$0.035` (1K/1.5K) · `$0.06` (2K) · `$0.13` (4K) · RGBA PNG | [seedream-5.5-spicy](https://hotapi.ai/en/models/seedream-5.5-spicy) |
| **Qwen Image 3.0** text-to-image | [`qwen_image_3_0_text_to_image.py`](python/qwen_image_3_0_text_to_image.py) | [`qwen-image-3-0-text-to-image.ts`](typescript/qwen-image-3-0-text-to-image.ts) | `$0.045` (`<=2.25 MP`) · `$0.090` (`up to 2048*2048`) | [qwen-image-3.0-spicy](https://hotapi.ai/en/models/qwen-image-3.0-spicy) |
| **FlashVSR** video upscaler | [`flashvsr_upscale.py`](python/flashvsr_upscale.py) | [`flashvsr-upscale.ts`](typescript/flashvsr-upscale.ts) | `$0.024/s` (720p) · `$0.036/s` (1080p) · `$0.048/s` (2K) · `$0.08/s` (4K) | [flashvsr-spicy](https://hotapi.ai/en/models/flashvsr-spicy) |
| **Seedance 2.5** text-to-video | [`seedance_2_5_text_to_video.py`](python/seedance_2_5_text_to_video.py) | [`seedance-2-5-text-to-video.ts`](typescript/seedance-2-5-text-to-video.ts) | `$0.2056/s` (480p) · `$0.4624/s` (720p) · `$1.1372/s` (1080p) | [seedance-2.5-spicy](https://hotapi.ai/en/models/seedance-2.5-spicy) |
| **Seedance 2.5** reference-to-video | [`seedance_2_5_reference_to_video.py`](python/seedance_2_5_reference_to_video.py) | [`seedance-2-5-reference-to-video.ts`](typescript/seedance-2-5-reference-to-video.ts) | Same per-second rates (input + output billed) | [seedance-2.5-spicy](https://hotapi.ai/en/models/seedance-2.5-spicy) |
| **HMAC webhook receiver** | [`webhook_server.py`](python/webhook_server.py) | [`webhook-server.ts`](typescript/webhook-server.ts) | Constant-time `HotAPI-Signature` + SQLite dedupe | [Webhooks guide](https://hotapi.ai/en/docs/guides/webhooks) |

*Focused starters:* [`seedance-api-starter`](https://github.com/Dikese411980/seedance-api-starter) · [`wan-video-api-starter`](https://github.com/Dikese411980/wan-video-api-starter) · [`minimax-h3-api-starter`](https://github.com/Dikese411980/minimax-h3-api-starter)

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

python seedance_2_6_text_to_video.py
python wan_3_0_text_to_video.py
python happywan_unrestricted_text_to_video.py
python minimax_h3_recast.py https://example.com/driving.mp4 ./character.png
python seedream_5_5_text_to_image.py
python qwen_image_3_0_text_to_image.py
python flashvsr_upscale.py https://example.com/clip.mp4
```

**Node.js 22.18+** (runs TypeScript directly, no build step)

```bash
cd typescript
npm install

node seedance-2-6-text-to-video.ts
node wan-3-0-text-to-video.ts
node happywan-unrestricted-text-to-video.ts
node minimax-h3-recast.ts https://example.com/driving.mp4 ./character.png
node seedream-5-5-text-to-image.ts
node qwen-image-3-0-text-to-image.ts
node flashvsr-upscale.ts https://example.com/clip.mp4
```

Each run spends credits. Defaults use the shortest duration and lowest resolution; see [pricing](https://hotapi.ai/en/pricing) before raising them.

## Resume without paying twice

Each script prints a `JOB_ID` and sends it as the `Idempotency-Key`. If a script stops early, rerun it with the same ID and input to pick up the same task:

```bash
JOB_ID=demo-1234 python wan_3_0_text_to_video.py
```

In production, derive this key from your own record (order or render ID). Failed tasks auto-refund 100%; use a new ID to retry.

## Receive webhooks

1. Copy your signing secret from **Dashboard → Webhooks** and start a receiver on port 8000:

   ```bash
   export HOTAPI_WEBHOOK_SECRET="whsec_..."
   uvicorn webhook_server:app --port 8000   # in python/
   node webhook-server.ts                   # or in typescript/
   ```

2. Expose port 8000 through a public HTTPS tunnel, then submit a task from another terminal:

   ```bash
   HOTAPI_WEBHOOK_URL="https://your-tunnel.example.com/hooks/hotapi" python seedance_2_6_text_to_video.py
   ```

The receiver verifies `HotAPI-Signature` (`t=<unix_seconds>,v1=<hmac_sha256_hex>`) over raw bytes, rejects timestamps older than 300 seconds, deduplicates on `HotAPI-Event-Id` in SQLite, and acknowledges repeated deliveries.

## Tests

CI runs every example against a local mock that validates each request with the live [OpenAPI schema](https://api.hotapi.ai/docs/json). It uses no API key and spends no credits.

```bash
pip install -r tests/requirements.txt
npm ci --prefix typescript
pytest
```

## More

[Documentation](https://hotapi.ai/en/docs/getting-started) · [All models](https://hotapi.ai/en/models) · [Pricing](https://hotapi.ai/en/pricing) · [Official Python SDK (`hotapi`)](https://pypi.org/project/hotapi/) · [Official TypeScript SDK (`hotapi-sdk`)](https://www.npmjs.com/package/hotapi-sdk) · [Agent skills](https://github.com/Dikese411980/hotapi-skill) · [MIT license](LICENSE)
