---
name: tuzipic
description: Generate images using Tu-Zi API (Gemini 3.1 Flash Image Preview). Use for text-to-image requests.
---

# Tu-Zi Pic Image Generation

Generate images using Tu-Zi API (Gemini 3.1 Flash Image Preview).

## Usage

Run the script using absolute path:

```bash
uv run ~/.openclaw/workspace-yerclaw/skills/tuzipic/scripts/generate_image.py --prompt "your image description" --filename "output-name.png" [--resolution 1K|2K|4K] [--api-key KEY]
```

## Default Workflow (draft → iterate → final)

Goal: fast iteration without burning time on 4K until the prompt is correct.

- Draft (1K): quick feedback loop
  - `uv run ~/.openclaw/workspace-yerclaw/skills/tuzipic/scripts/generate_image.py --prompt "<draft prompt>" --filename "yyyy-mm-dd-hh-mm-ss-draft.png" --resolution 1K`
- Iterate: adjust prompt in small diffs; keep filename new per run
- Final (4K): only when prompt is locked
  - `uv run ~/.openclaw/workspace-yerclaw/skills/tuzipic/scripts/generate_image.py --prompt "<final prompt>" --filename "yyyy-mm-dd-hh-mm-ss-final.png" --resolution 4K`

## Resolution Options

- **1K** (default) - ~1024px resolution
- **2K** - ~2048px resolution  
- **4K** - ~4096px resolution

Map user requests to API parameters:
- No mention of resolution → `1K`
- "low resolution", "1080", "1080p", "1K" → `1K`
- "2K", "2048", "normal", "medium resolution" → `2K`
- "high resolution", "high-res", "hi-res", "4K", "ultra" → `4K`

## API Key

The script checks for API key in this order:
1. `--api-key` argument (use if user provided key in chat)
2. `TUZI_API_KEY` environment variable

If neither is available, the script exits with an error message.

## Preflight + Common Failures (fast fixes)

- Preflight:
  - `command -v uv` (must exist)
  - `test -n "$TUZI_API_KEY"` (or pass `--api-key`)

- Common failures:
  - `Error: No API key provided.` → set `TUZI_API_KEY` or pass `--api-key`
  - "quota/permission/403" style API errors → wrong key, no access, or quota exceeded

## Filename Generation

Generate filenames with the pattern: `yyyy-mm-dd-hh-mm-ss-name.png`

**Format:** `{timestamp}-{descriptive-name}.png`
- Timestamp: Current date/time in format `yyyy-mm-dd-hh-mm-ss` (24-hour format)
- Name: Descriptive lowercase text with hyphens
- Keep the descriptive part concise (1-5 words typically)
- Use context from user's prompt or conversation

Examples:
- Prompt "A serene Japanese garden" → `2025-11-23-14-23-05-japanese-garden.png`
- Prompt "sunset over mountains" → `2025-11-23-15-30-12-sunset-mountains.png`

## Output

- Saves PNG to current directory (or specified path if filename includes directory)
- Script outputs the full path to the generated image
- **Do not read the image back** - just inform the user of the saved path

## Examples

**Generate new image:**
```bash
uv run ~/.openclaw/workspace-yerclaw/skills/tuzipic/scripts/generate_image.py --prompt "A cute 3D chibi miniature coffee shop" --filename "2025-03-05-17-30-00-chibi-coffee-shop.png" --resolution 1K
```

**High resolution:**
```bash
uv run ~/.openclaw/workspace-yerclaw/skills/tuzipic/scripts/generate_image.py --prompt "Cyberpunk city at night" --filename "2025-03-05-17-35-00-cyberpunk-city.png" --resolution 4K
```
