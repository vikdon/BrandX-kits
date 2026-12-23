"""Rebuild community kits and check the whole collection against BRANDX 1.0."""

import argparse
from datetime import date
import io
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
TOKENS = "tokens/brand.tokens.json"
REFERENCE = "assets/reference.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_pairs(items):
    data = {}
    for key, value in items:
        require(key not in data, f"Duplicate JSON key {key!r}")
        data[key] = value
    return data


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()


def source(url):
    address = urlsplit(url)
    require(address.scheme == "https" and address.hostname and not address.username,
            f"Expected an HTTPS source, got {url!r}")
    return url


def color(code):
    require(re.fullmatch(r"#[A-F0-9]{6}", code), f"Invalid sRGB value {code!r}")
    components = [round(c / 255, 8) for c in bytes.fromhex(code[1:])]
    return {"colorSpace": "srgb", "components": components, "hex": code}


def text_on(code):
    channels = color(code)["components"]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
    luminance = sum(c * w for c, w in zip(linear, (.2126, .7152, .0722)))
    return "black" if (luminance + .05) / .05 >= 1.05 / (luminance + .05) else "white"


def token_ref(key):
    return TOKENS + "#" + key


def alias(key):
    return {"$value": "{" + key + "}"}


def community(row, bx):
    """Keep factual references and editorial choices in separate token groups."""
    source(row["website"])
    source(row["identity"]["source"])
    require(row["identity"]["observation"].strip(), "Missing identity note")
    date.fromisoformat(row["reviewed"])
    palette = {"$type": "color"}
    for key, swatch in row["colors"].items():
        require(SLUG.fullmatch(key) and swatch["context"].strip(), f"Check swatch {key!r}")
        palette[key] = {"$value": color(swatch["hex"]),
                        "$description": swatch["context"] + " · " + source(swatch["source"])}
    faces = {"$type": "fontFamily"}
    index = {}
    for i, face in enumerate(row["fonts"], 1):
        key = f"face{i}"
        name = face["family"]
        require(name.strip() and name not in index and face["context"].strip(), "Check font source")
        index[name] = key
        faces[key] = {"$value": name,
                      "$description": face["context"] + " · " + source(face["source"])}
    choice = row["preview"]
    accent = choice["accent"]
    on_accent = text_on(row["colors"][accent]["hex"])
    preview = {
        "$description": "Editorial roles for a neutral specimen. Verify production choices with the brand owner.",
        "white": {"$type": "color", "$value": color("#FFFFFF")},
        "black": {"$type": "color", "$value": color("#000000")},
        "foreground": alias("preview.black"), "background": alias("preview.white"),
        "accent": alias("palette." + accent), "on-accent": alias("preview." + on_accent),
    }
    for role in ("heading", "body"):
        preview[role] = alias("families." + index[choice[role]])
    tokens = {"palette": palette, "families": faces, "preview": preview}
    note = row["identity"]["observation"]
    author = "Viktor Donner"
    core = {
        "brand": {"id": row["id"], "name": row["name"], "revision": row["revision"],
                  "description": "Independent community reference. " + note +
                  " See assets/reference.json for sources and scope. No manufacturer endorsement."},
        "metadata": {"author": author, "modified": row["reviewed"]},
        "assets": [{
            "id": "reference", "path": REFERENCE,
            "source": "Editorial research on " + row["name"] + ". Individual sources are listed in the reference file.",
            "rights": {"holder": author, "license": "CC-BY-4.0",
                       "restrictions": "Applies to original annotations only. No rights in third-party marks, fonts or linked material are granted."}
        }],
        "colors": [{"role": role, "token": token_ref("preview." + role)}
                   for role in ("foreground", "background", "accent", "on-accent")],
        "fonts": [{"role": role, "family": token_ref("preview." + role)}
                  for role in ("heading", "body")],
    }
    reference = {
        "category": "Independent community reference",
        "scope": "Each observation applies to the cited context and edition. A website sample may vary by date, campaign or market.",
        "usage": [
            "Use palette and families to inspect cited observations. Preview roles are editorial selections.",
            "Use a system fallback if a referenced font is unavailable. No font files or automotive logos are included.",
            "Obtain approved artwork, type licenses and current market guidance from the rights holder before production.",
        ],
        "record": {k: v for k, v in row.items() if k != "path"},
    }
    parts = {"core.json": encode(core), TOKENS: encode(tokens), REFERENCE: encode(reference)}
    types = {name: bx.media_type(name) for name in parts}
    parts["manifest.json"] = bx.make_manifest(types)
    types["manifest.json"] = "application/json"
    bx.validate(parts, types)
    output = io.BytesIO()
    bx.write_package(output, parts, types)
    return output.getvalue()


def update_table(rows, build):
    """Keep the rendered GitHub index in sync with the editable catalog."""
    doc = ROOT / "README.md"
    original = doc.read_text(encoding="utf-8")
    start, end = "<!-- catalog:start -->", "<!-- catalog:end -->"
    require(original.count(start) == original.count(end) == 1, "Missing README table markers")
    before, remainder = original.split(start)
    _, after = remainder.split(end)
    table = ["| Download | Swatches | Preview accent | Preview heading |", "| --- | ---: | --- | --- |"]
    prefix = "https://raw.githubusercontent.com/vikdon/BrandX-kits/main/"
    for row in rows:
        name, preview = row["name"], row["preview"]
        require(not re.search(r"[\\\n\r|<>\[\]`]", name + preview["heading"]), "Invalid table text")
        accent = row["colors"][preview["accent"]]["hex"]
        table.append(f"| [{name}]({prefix}{row['path']}) | {len(row['colors'])} | "
                     f"`{accent}` | {preview['heading']} |")
    expected = before + start + "\n\n" + "\n".join(table) + "\n\n" + end + after
    if build:
        doc.write_text(expected, encoding="utf-8", newline="\n")
    else:
        require(original == expected, "The README table is stale. Run with --build.")


def run():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("reference", type=Path, help="Local checkout of vikdon/BrandX v1.0.0")
    cli.add_argument("--build", action="store_true", help="Regenerate automotive kits before validation")
    args = cli.parse_args()
    tools = args.reference.resolve() / "tools"
    require((tools / "brandx.py").is_file(), "Pass the root of your local BrandX v1.0.0 checkout.")
    sys.path.insert(0, str(tools))
    import brandx as bx

    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)
    require(catalog["format"] == "BRANDX" and catalog["formatVersion"] == bx.VERSION == "1.0",
            "Incompatible catalog or reference tool")
    ids, files, generated = set(), set(), {}
    automotive = catalog["automotive"]
    require(automotive == sorted(automotive, key=lambda row: row["id"]), "Sort entries by ID")
    for row in catalog["examples"] + automotive:
        slug = row["id"]
        require(SLUG.fullmatch(slug) and slug not in ids, f"Invalid or duplicate ID {slug}")
        ids.add(slug)
        path = row["path"]
        require(path not in files, f"Duplicate path {path}")
        target = ROOT / path
        require(target.resolve().is_relative_to(ROOT) and not target.is_symlink(),
                f"Unsafe kit path {path}")
        if row in automotive:
            require(path == f"kits/automotive/{slug}.brandx", f"Check path {path}")
            generated[path] = community(row, bx)
        else:
            require(re.fullmatch(r"examples/[a-z][a-z0-9-]*\.brandx", path), f"Check example {path}")
        files.add(path)
    update_table(automotive, args.build)
    if args.build:
        for path, data in generated.items():
            dest = ROOT / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    actual = {p.relative_to(ROOT).as_posix() for folder in ("examples", "kits")
              for p in (ROOT / folder).rglob("*.brandx")}
    require(actual == files, f"Missing or uncatalogued kits {sorted(actual ^ files)}")
    for row in catalog["examples"] + automotive:
        path = row["path"]
        target = ROOT / path
        parts, types = bx.read_package(target)
        bx.validate(parts, types)
        brand = json.loads(parts["core.json"])["brand"]
        require((brand["id"], brand["name"]) == (row["id"], row["name"]), f"Identity mismatch in {path}")
        if path in generated:
            require(target.read_bytes() == generated[path], f"Stale kit {path}. Run with --build.")
        print("OK", path)
    print(f"Validated {len(files)} kits against BRANDX {bx.VERSION}.")


if __name__ == "__main__":
    try:
        run()
    except (ValueError, KeyError, TypeError, OSError, ImportError) as error:
        sys.exit(f"Collection check failed: {error}")
