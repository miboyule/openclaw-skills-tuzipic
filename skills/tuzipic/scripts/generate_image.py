#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "requests>=2.31.0",
# ]
# ///
"""
Generate images using Tu-Zi API (Gemini 3.1 Flash Image Preview).

Usage:
    uv run generate_image.py --prompt "your image description" --filename "output.png" [--resolution 1K|2K|4K] [--api-key KEY]
"""

import argparse
import os
import sys
import base64
import requests
from datetime import datetime
from pathlib import Path


def get_api_key(provided_key: str | None) -> str | None:
    """Get API key from argument first, then environment."""
    if provided_key:
        return provided_key
    return os.environ.get("TUZI_API_KEY")


def main():
    parser = argparse.ArgumentParser(
        description="Generate images using Tu-Zi API (Gemini 3.1 Flash Image Preview)"
    )
    parser.add_argument(
        "--prompt", "-p",
        required=True,
        help="Image description/prompt"
    )
    parser.add_argument(
        "--filename", "-f",
        required=True,
        help="Output filename (e.g., sunset-mountains.png)"
    )
    parser.add_argument(
        "--resolution", "-r",
        choices=["1K", "2K", "4K"],
        default="1K",
        help="Output resolution: 1K (default), 2K, or 4K"
    )
    parser.add_argument(
        "--api-key", "-k",
        help="Tu-Zi API key (overrides TUZI_API_KEY env var)"
    )

    args = parser.parse_args()

    # Get API key
    api_key = get_api_key(args.api_key)
    if not api_key:
        print("Error: No API key provided.", file=sys.stderr)
        print("Please either:", file=sys.stderr)
        print("  1. Provide --api-key argument", file=sys.stderr)
        print("  2. Set TUZI_API_KEY environment variable", file=sys.stderr)
        sys.exit(1)

    # API endpoint
    api_url = "https://api.tu-zi.com/v1/images/generations"
    
    # Resolution to size mapping
    size_map = {
        "1K": "1024x1024",
        "2K": "2048x2048",
        "4K": "4096x4096"
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    payload = {
        "model": "gemini-3.1-flash-image-preview",
        "prompt": args.prompt,
        "n": 1,
        "size": size_map[args.resolution]
    }
    
    print(f"🎨 Generating image with Tu-Zi API...")
    print(f"   Prompt: {args.prompt[:100]}{'...' if len(args.prompt) > 100 else ''}")
    print(f"   Resolution: {args.resolution} ({size_map[args.resolution]})")
    
    try:
        response = requests.post(api_url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        
        if "data" in result and len(result["data"]) > 0:
            image_data = result["data"][0]
            
            # Handle both URL and base64 formats
            image_url = image_data.get("url")
            image_base64 = image_data.get("image") or image_data.get("b64_json")
            
            output_path = Path(args.filename)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            if image_url:
                # Download from URL
                print(f"\n✅ Image generated successfully!")
                print(f"   URL: {image_url}")
                
                img_response = requests.get(image_url, timeout=30)
                img_response.raise_for_status()
                
                with open(output_path, "wb") as f:
                    f.write(img_response.content)
                    
            elif image_base64:
                # Decode base64
                print(f"\n✅ Image generated successfully!")
                
                # Handle data:image/png;base64, prefix
                if "," in image_base64:
                    image_base64 = image_base64.split(",")[1]
                
                image_bytes = base64.b64decode(image_base64)
                
                with open(output_path, "wb") as f:
                    f.write(image_bytes)
            else:
                print(f"Error: No image data in response", file=sys.stderr)
                print(f"Response: {result}", file=sys.stderr)
                sys.exit(1)
            
            print(f"   Saved to: {output_path.absolute()}")
            
        else:
            print(f"Error: No image data in response", file=sys.stderr)
            print(f"Response: {result}", file=sys.stderr)
            sys.exit(1)
            
    except requests.exceptions.RequestException as e:
        print(f"Error: API request failed: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
