# Elite Chippy & Maintenance website

Static rebuild of [elitechippymaintenance.com.au](https://www.elitechippymaintenance.com.au/) for Ali, qualified carpenter, Melbourne.
Plain HTML, CSS and JavaScript — no framework, no build step needed to host it. The repo root is the web root.
Links are relative, so it works at a domain root or in a subfolder.

**Preview:** https://digitalmovement-au.github.io/EliteChippyMaintenance/ (GitHub Pages). Pages is static hosting only, so the forms
show their "call Ali" error there; they send on PHP hosting.

## Pages (same URLs as the current site)

| Page | URL |
|---|---|
| Home | `/` |
| Services | `/services/` |
| Decks | `/decks/` |
| Pergolas | `/pergolas/` |
| Doors and frames | `/doors-and-frames/` |
| Interior fit-outs | `/interior-fit-outs/` |
| Repairs and installations | `/repairs-and-installations/` |
| General maintenance | `/property-maintenance/` |
| Handyman | `/handyman/` |
| Commercial carpentry | `/commercial-carpentry/` |
| About | `/about/` |
| Contact | `/contact/` (with `#quote`, `#book`, `#callback`) |
| Service areas | `/service-areas/` |

Title tags, meta descriptions, copy and FAQs come from the content doc (30 Nov 2026).

## Before you go live

1. **Photos.** The page photos use the same file names as the current site. Copy them across once, from the repo root:
   ```sh
   sh tools/fetch-images.sh
   ```
   Then commit the `img/` folder. To use Ali's own job photos later, replace a file with one of the same name (keep WebP, roughly the same shape).
2. **Forms.** All three forms (quote with up to 5 photos, callback, booking) post to `api/send.php`, which emails
   `elitechippymaintenance@hotmail.com` with the photos attached. This needs PHP hosting (most cPanel hosts).
   Set `FROM_EMAIL` in `api/send.php` to an address on the site's own domain so the mail is not marked as spam.
   To use another form service instead (Formspree, Netlify Forms, etc.), add `data-endpoint="https://…"` to the `<body>` tag in `tools/build.py` and rebuild.
3. **Search Console.** Submit `/sitemap.xml`.

## Editing content

Copy lives in `tools/content.py`; layout in `tools/build.py`. After editing, rebuild the HTML:

```sh
python3 tools/build.py
```

Styles: `assets/css/site.css`. Behaviour (forms, sliders, FAQ, menu): `assets/js/site.js`. Fonts (Plus Jakarta Sans, Inter) are self-hosted in `assets/fonts/`.

## What's built in

- Sticky header with click-to-call and Free quote; mobile menu and a call / quote bar on phones
- Multi-step quote form: job type → questions for that job → up to 5 photos (resized in the browser) → contact details
- Callback form and book-a-time form (job, next 12 days excluding Sundays, time of day)
- Before-and-after sliders (drag, or keyboard arrows)
- FAQ accordions on Home and every service page
- SEO: canonical URLs, Open Graph, LocalBusiness / Service / FAQ / Breadcrumb schema, sitemap, robots.txt, custom 404
- Accessibility: skip link, keyboard-friendly menus and forms, visible focus, reduced-motion support
