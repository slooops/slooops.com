# Jack Sloop • slooops.com

Personal portfolio, plus privacy policies and App Store links for my iOS apps.

## Stack

- Plain HTML/CSS, no build step — everything served lives in `public/`
- Inter / Inter Display via rsms.me
- Hosted on Cloudflare Workers (static assets), config in `wrangler.jsonc`

## Develop & deploy

```bash
npx wrangler dev      # local preview at http://localhost:8787
npx wrangler deploy   # ship to slooops.com
```

## Notes

- `public/og.png` is the home page's link preview. It's drawn by `python3 scripts/og.py` (needs Pillow and Inter), so rebuild it after changing the About window or the desktop look.
- `public/orrery/` is built output from the private `slooops/orrery` repo. Don't edit it here: run `npm run build:site` in that repo (checked out next to this one) and commit the result.
- `public/sleepless/Sleepless.zip` and `public/dusk/Dusk.zip` are signed, notarized builds. To update one, run `./release.sh` in that app's repo and copy the zip from its `build.noindex/`.
- `public/globe/` is a copy of `public/` from the private `slooops/ascii-globe` repo. Edit it there and copy it over.
- Cloudflare caps each file at 25 MB. Compress big PDFs first:
  `gs -sDEVICE=pdfwrite -dPDFSETTINGS=/printer -dColorConversionStrategy=/RGB -dColorImageResolution=220 -dGrayImageResolution=220 -dNOPAUSE -dBATCH -sOutputFile=out.pdf in.pdf`
- Derived from [slooops.github.io](https://github.com/slooops/slooops.github.io), minus the code-stats chart.
