"""Rebuild community kits and check the whole collection against BRANDX 1.0."""

import argparse
from datetime import date
import hashlib
from html import escape
import io
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
TOKENS = "tokens/brand.tokens.json"
REFERENCE = "assets/reference.json"
LOGO = "assets/logo.svg"
# Source previews use white in GitHub's dark theme. The packaged mark is transparent.
PREVIEW = b' style="background:#fff"'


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


def inspect_logo(path, bx):
    data = path.read_bytes()
    if data.startswith(b"<svg" + PREVIEW):
        data = data.replace(PREVIEW, b"", 1)
    bx.check_asset(LOGO, data)
    fills = [child.attrib["fill"] for child in ElementTree.fromstring(data)]
    return data, {"fills": list(dict.fromkeys(fills)), "sha256": hashlib.sha256(data).hexdigest()}


def read_logo(row, bx):
    slug, mark = row["id"], row["logo"]
    path = ROOT / "logos" / (slug + ".svg")
    require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(ROOT),
            f"Missing or unsafe logo for {slug}")
    source(mark["source"])
    source(mark["terms"])
    for field in ("credit", "variant", "license"):
        require(mark[field].strip(), f"Missing logo {field} for {slug}")
    for field in ("sourceSha256", "sha256"):
        require(re.fullmatch(r"[a-f0-9]{64}", mark[field]), f"Invalid {field} for {slug}")
    data, info = inspect_logo(path, bx)
    require(info["fills"] == mark["fills"], f"Check logo fills for {slug}")
    require(info["sha256"] == mark["sha256"],
            f"Check the logo digest for {slug}. Review its source and update the catalog.")
    return data


def community(row, category, bx):
    """Keep factual references and editorial choices in separate token groups."""
    logo = read_logo(row, bx)
    mark = row["logo"]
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
                  " See assets/reference.json for sources and scope. No endorsement by the brand owner."},
        "metadata": {"author": author, "modified": row["reviewed"]},
        "logos": [{"role": "primary", "asset": "logo"}],
        "assets": [{
            "id": "logo", "path": LOGO,
            "source": mark["source"],
            "rights": {
                "holder": row["name"] + " and the respective artwork and trademark holders",
                "license": mark["license"],
                "restrictions": "Identification and testing. BRANDX grants no trademark rights. "
                                "Check the current artwork and usage terms with the brand owner before publication."
            }
        }, {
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
        "category": category,
        "type": "Independent community reference",
        "logo": "The primary role selects this kit’s reference artwork. The source and its edition may "
                "differ from the identity described in the notes. Fills and framing are set for a light preview.",
        "scope": "Each observation applies to the cited context and edition. A website sample may vary by date, campaign or market.",
        "usage": [
            "Use palette and families to inspect cited observations. Preview roles are editorial selections.",
            "Use a system fallback if a referenced font is unavailable. This reference does not include font files.",
            "Obtain approved artwork, type licenses and current market guidance from the rights holder before production.",
        ],
        "record": {k: v for k, v in row.items() if k != "path"},
    }
    parts = {"core.json": encode(core), TOKENS: encode(tokens), LOGO: logo, REFERENCE: encode(reference)}
    types = {name: bx.media_type(name) for name in parts}
    parts["manifest.json"] = bx.make_manifest(types)
    types["manifest.json"] = "application/json"
    bx.validate(parts, types)
    output = io.BytesIO()
    bx.write_package(output, parts, types)
    return output.getvalue()


def update_table(catalog, build):
    """Generate an equally weighted, expandable directory for each category."""
    doc = ROOT / "README.md"
    original = doc.read_text(encoding="utf-8")
    start, end = "<!-- catalog:start -->", "<!-- catalog:end -->"
    require(original.count(start) == original.count(end) == 1, "Missing README table markers")
    before, remainder = original.split(start)
    _, after = remainder.split(end)
    lines = []
    prefix = "https://raw.githubusercontent.com/vikdon/BrandX-kits/main/"
    for key, label in catalog["categories"].items():
        lines.extend(["<details>", f"<summary><strong>{escape(label)}</strong></summary>", "",
                      "| Logo | Download kit | Accent | Heading |", "| :---: | --- | --- | --- |"])
        for row in catalog[key]:
            name, preview = row["name"], row["preview"]
            require(not re.search(r"[\\\n\r|<>\[\]`]", name + preview["heading"]), "Invalid table text")
            accent = row["colors"][preview["accent"]]["hex"]
            image = f'<img src="logos/{row["id"]}.svg" width="72" height="46" alt="">'
            lines.append(f"| {image} | [{name}]({prefix}{row['path']}) | "
                         f"`{accent}` | {preview['heading']} |")
        lines.extend(["", f"[Browse {label} files](kits/{key}/)", "", "</details>", ""])
    expected = before + start + "\n\n" + "\n".join(lines) + "\n" + end + after
    if build:
        doc.write_text(expected, encoding="utf-8", newline="\n")
    else:
        require(original == expected, "The README directory is stale. Run with --build.")


def entries(catalog):
    categories = catalog["categories"]
    require(categories and list(categories) == sorted(categories), "Sort category keys alphabetically")
    reserved = {"format", "formatVersion", "collectionVersion", "examples", "categories"}
    require(not reserved.intersection(categories) and set(catalog) == reserved.union(categories),
            "Check the category index against the catalog arrays")
    for row in catalog["examples"]:
        yield None, row
    for group, label in categories.items():
        require(SLUG.fullmatch(group) and label.strip() and "\n" not in label, "Check category name")
        rows = catalog[group]
        require(rows and rows == sorted(rows, key=lambda row: row["id"]), f"Sort {group} by ID")
        for row in rows:
            yield group, row


def verify_identity(parts, row, seen):
    """Examples and generated references must expose a usable primary logo."""
    core = json.loads(parts["core.json"])
    brand = core["brand"]
    path = row["path"]
    require((brand["id"], brand["name"]) == (row["id"], row["name"]), f"Identity mismatch in {path}")
    require(core.get("colors") and core.get("fonts"), f"Missing colors or font roles in {path}")
    primary = [r["asset"] for r in core.get("logos", []) if r["role"] == "primary"]
    require(len(primary) == 1, f"Expected a single primary logo in {path}")
    assets = {item["id"]: item for item in core["assets"]}
    image = parts[assets[primary[0]]["path"]]
    digest = hashlib.sha256(image).hexdigest()
    require(image and digest not in seen, f"Missing or duplicate primary logo in {path}")
    seen.add(digest)


def run():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("reference", type=Path, help="Local checkout of vikdon/BrandX v1.0.0")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--inspect-logo", type=Path, metavar="SVG", help="Show the packaged logo fills and SHA-256 digest")
    mode.add_argument("--build", action="store_true", help="Regenerate community kits and the README directory")
    args = cli.parse_args()
    tools = args.reference.resolve() / "tools"
    require((tools / "brandx.py").is_file(), "Pass the root of your local BrandX v1.0.0 checkout.")
    sys.path.insert(0, str(tools))
    import brandx as bx

    if args.inspect_logo:
        _, info = inspect_logo(args.inspect_logo, bx)
        print(json.dumps(info, indent=2))
        return
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)
    require(catalog["format"] == "BRANDX" and catalog["formatVersion"] == bx.VERSION == "1.0",
            "Incompatible catalog or reference tool")
    ids, files, generated, masters = set(), set(), {}, set()
    rows = list(entries(catalog))
    for group, row in rows:
        slug = row["id"]
        require(SLUG.fullmatch(slug) and slug not in ids, f"Invalid or duplicate ID {slug}")
        ids.add(slug)
        path = row["path"]
        require(path not in files, f"Duplicate path {path}")
        target = ROOT / path
        require(target.resolve().is_relative_to(ROOT) and not target.is_symlink(), f"Unsafe kit path {path}")
        if group:
            require(path == f"kits/{group}/{slug}.brandx", f"Check path {path}")
            masters.add(f"logos/{slug}.svg")
            generated[path] = community(row, group, bx)
        else:
            require(re.fullmatch(r"examples/[a-z][a-z0-9-]*\.brandx", path), f"Check example {path}")
        files.add(path)
    sources = {p.relative_to(ROOT).as_posix() for p in (ROOT / "logos").rglob("*.svg")}
    require(masters == sources, f"Unmatched artwork {sorted(masters ^ sources)}")
    update_table(catalog, args.build)
    if args.build:
        for path, data in generated.items():
            dest = ROOT / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    actual = {p.relative_to(ROOT).as_posix() for folder in ("examples", "kits")
              for p in (ROOT / folder).rglob("*.brandx")}
    require(actual == files, f"Missing or uncatalogued kits {sorted(actual ^ files)}")
    seen = set()
    for _, row in rows:
        path = row["path"]
        target = ROOT / path
        parts, types = bx.read_package(target)
        bx.validate(parts, types)
        verify_identity(parts, row, seen)
        if path in generated:
            require(target.read_bytes() == generated[path], f"Stale kit {path}. Run with --build.")
        print("OK", path)
    print(f"Collection validated against BRANDX {bx.VERSION}.")


if __name__ == "__main__":
    try:
        run()
    except (ValueError, KeyError, TypeError, OSError, ImportError) as error:
        sys.exit(f"Collection check failed: {error}")
