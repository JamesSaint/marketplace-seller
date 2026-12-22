#!/usr/bin/env python3
"""Reads photos of one item with a vision model in Ollama on this computer, and prints draft facts as JSON.

  python3 scripts/draft-local.py inbox/shed-fittings/cabin-hook-1.jpg
  python3 scripts/draft-local.py --model qwen3-vl:4b --note "from the shed" photo.jpg

One clear photo at a time works best. Photos go to localhost only. The answer is a draft: compare it with the photos before using it.
"""
import argparse, base64, json, subprocess, sys, tempfile, urllib.error, urllib.request
from pathlib import Path

URL = "http://127.0.0.1:11434/api/chat"
FIELDS = {"item": "string", "brand": "string", "size": "string", "included": "array",
          "flaws": "array", "readable_text": "array", "unsure": "array"}
PROMPT = """These photos show ONE second-hand item for sale in the UK. Report only what you can see.
- item: a plain name for the thing being sold, not the floor or the tape measure.
- brand: only if you can read it on the item. Otherwise an empty string.
- size: only from a tape measure or label in the photo, with "about", in cm. Otherwise an empty string.
- included: the separate parts shown.
- flaws: visible wear, rust, stains, damage.
- readable_text: exact words you can read on the item.
- unsure: questions the seller must answer.
Do not guess a price, age, material or whether it works. Use British English."""


def schema():
    props = {k: ({"type": "array", "items": {"type": "string"}} if t == "array" else {"type": "string"})
             for k, t in FIELDS.items()}
    return {"type": "object", "properties": props, "required": list(FIELDS)}


def encode(path, folder, number):
    """Shrink with macOS sips when it is there, which also converts HEIC. Otherwise send the file as it is."""
    small = Path(folder) / f"{number}.jpg"
    try:
        subprocess.run(["sips", "-s", "format", "jpeg", "-Z", "1280", str(path), "--out", str(small)],
                       check=True, capture_output=True)
        path = small
    except (OSError, subprocess.CalledProcessError):
        pass
    return base64.b64encode(Path(path).read_bytes()).decode()


def parse(reply):
    """Accept only the shape we asked for."""
    facts = json.loads(reply)
    if not isinstance(facts, dict):
        raise ValueError("not a JSON object")
    for key, kind in FIELDS.items():
        value = facts.get(key)
        ok = isinstance(value, str) if kind == "string" else isinstance(value, list) and all(isinstance(v, str) for v in value)
        if not ok:
            raise ValueError(f"{key} is missing or the wrong type")
    if not facts["item"].strip():
        raise ValueError("no item named")
    return {k: facts[k] for k in FIELDS}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("photos", nargs="+")
    p.add_argument("--model", default="qwen3-vl:4b")
    p.add_argument("--note", default="", help="anything the seller told you")
    p.add_argument("--timeout", type=int, default=120, help="seconds to wait (default 120)")
    a = p.parse_args()
    missing = [f for f in a.photos if not Path(f).is_file()]
    if missing:
        sys.exit("Photo not found: " + ", ".join(missing))
    with tempfile.TemporaryDirectory() as folder:
        images = [encode(f, folder, n) for n, f in enumerate(a.photos)]
    prompt = PROMPT + (f"\nThe seller says: {a.note}" if a.note else "")
    # Vision models such as qwen3-vl reason before answering, so leave room for both.
    # Keep the model's own temperature: forcing it to 0 made the reasoning loop.
    body = {"model": a.model, "stream": False, "format": schema(),
            "options": {"num_ctx": 16384, "num_predict": 4000},
            "messages": [{"role": "user", "content": prompt, "images": images}]}
    request = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # localhost only, never through a proxy
    try:
        with opener.open(request, timeout=a.timeout) as r:
            reply = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Ollama refused: {e.read().decode(errors='replace')[:300]}")
    except TimeoutError:
        sys.exit(f"No answer in {a.timeout} seconds. Nothing was saved. Try one photo, or describe the item instead.")
    except OSError as e:
        sys.exit(f"Cannot reach Ollama on this computer: {e}")
    if reply.get("done_reason") == "length":
        sys.exit("The model ran out of room before finishing. Nothing was saved. Try fewer photos.")
    try:
        facts = parse(reply["message"]["content"])
    except (KeyError, ValueError) as e:
        sys.exit(f"The model gave an unusable answer ({e}). Nothing was saved. Try again or use a larger vision model.")
    print(json.dumps({"read_by": a.model, "checked": False, **facts}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
