# Contributing to BRANDX Kits

For a correction, open an issue with the kit ID, affected value, market, edition and public source. Do not upload confidential material. Reporting a correction does not require a build.

## Add or update a community kit

1. Choose a category in [catalog.json](catalog.json). To add a category, insert a lowercase hyphenated key and its display label in `categories`, then add a top-level array with the same key. Sort categories alphabetically.
2. Copy an existing record into the matching array. Give it a unique lowercase ID, a display name and the path `kits/<category>/<id>.brandx`. Sort records by ID. Start a new kit at revision `1`. For a correction, retain its ID and path and increment its revision.
3. Document an identifiable feature in your own words. Cite the identity, colors and text typefaces with public HTTPS sources. Give each value a context and distinguish brand guidance from a historical or third-party observation. Use uppercase sRGB hex. Map the preview accent to a color key and heading and body roles to cited family names.
4. Save the reference mark as `logos/<id>.svg`. Use artwork you can share and follow [the artwork notes](logos/NOTICE.md). Include the original source, its credit, the exact variant, license context and terms URL. Retain any required notices in `logo.notice` and the artwork notes. Do not submit font binaries, screenshots or a generated approximation of a logo.
5. Record `sourceSha256` for the original source file and `sha256` for the packaged SVG. List the actual path fills in `fills`. Update `reviewed` to the date you checked the references. Verify that the logo belongs to the correct brand and edition.

## Prepare an SVG

Use the [BRANDX static SVG profile](https://github.com/vikdon/BrandX/blob/v1.0.0/spec/core.md). The root has an integer `viewBox`. Each direct child is a path with `d` and an explicit six-digit hex `fill`. Convert shapes and flatten transforms before committing. Avoid scripts, stylesheets, text, external resources and embedded images.

The repository preview may start with `<svg style="background:#fff" ` for legibility in dark mode. The builder removes that exact attribute from the root before validating and embedding the SVG. Keep the SVG in UTF-8 with LF line endings. After the [Python setup](README.md#validate-a-download), print the prepared mark’s fills and packaged digest with this command. Replace the filename with your own.

```sh
python tools/kits.py ../BrandX-reference --inspect-logo logos/example.svg
```

Compute `sourceSha256` separately from the original downloaded file before conversion.

## Build and check

Follow the Python setup in the [README](README.md#validate-a-download). Run the following from the repository root.

```sh
python tools/kits.py ../BrandX-reference --build
python tools/kits.py ../BrandX-reference
git diff --stat
```

The builder refreshes the community files and README directory from local sources. The standalone examples stay unchanged. Compare the preview against the source, open the kit in the [editor](https://brandx.vikdon.com/editor/) and confirm that the primary logo appears on the identity page. Submit the catalog, source artwork, generated kit and README changes together.

Automated checks verify the package structure and reproducibility. Maintainers review artwork provenance and suitability separately. Submit only material that can be shared under its applicable terms.
