# Contributing to BRANDX Kits

For a correction, open an issue with the kit ID, affected value, market, edition and a public source. Do not upload confidential brand material. A correction can be proposed without running the build.

## Submit an automotive reference

1. Copy an entry in the `automotive` array of [catalog.json](catalog.json). Use a unique lowercase ID with hyphens, a matching `kits/automotive/<id>.brandx` path and the exact display name. Keep entries in ID order.
2. Write an original English observation about a distinguishing feature. Cite its source. Use HTTPS links to design systems, identity guides or specific brand pages. Label third-party and historical references. For a website observation, identify the visible element in `context`.
3. Supply at least one sourced sRGB hex value in uppercase and one documented font family. Use the spelling reported by the source. Keep logo lettering separate from a text typeface. Set the preview accent to a color key and the heading and body to listed family names. These roles only describe the example layout.
4. Set `reviewed` to the date you checked the references. For an update, keep the same ID and change the revision. Never imply authorization by a manufacturer. Do not add third-party artwork or font binaries to community entries.

## Build and check

Follow the Python setup in the [README](README.md#validate-a-download). From the root of this repository, run the following commands.

```sh
python tools/kits.py ../BrandX-reference --build
python tools/kits.py ../BrandX-reference
git diff --stat
```

The build rewrites the automotive files from the catalog and refreshes the generated README table. It leaves the four examples untouched. Check the kit in the [editor](https://brandx.vikdon.com/editor/) and submit the catalog, generated file and README changes together. For a new kit, remember to stage the new file.

The workflow checks every package against the reference implementation and compares the generated output with the committed files. Maintainers review the sources and licensing separately. Submit only material you can share under the [applicable licenses](README.md#rights-and-attribution).
