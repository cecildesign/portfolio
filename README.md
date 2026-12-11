# Portfolio

Static portfolio site. It uses plain HTML, CSS and JS, with a small Python script that generates the pages from one content file.

## Run locally
```sh
python3 -m http.server 8000
```
Then open http://localhost:8000

## Edit content
All homepage and case study text lives in `content/projects.json`. After editing it, rebuild:
```sh
python3 scripts/build.py
```
This regenerates `index.html`, `about.html` and every page in `work/`, so don't edit those files directly.

Text in `[square brackets]` appears highlighted in yellow on the page, as a to-do. Replace it before publishing.

### Content blocks
Each case study chapter is a list of blocks. Subheadings are numbered automatically (3.1, 3.2…).

| Block | Example |
|---|---|
| Paragraph | `{"p": "Text with **bold** and *italic*"}` |
| Numbered subheading | `{"h": "Too much waiting"}` |
| Bullets | `{"list": ["One", "Two"]}` |
| Problem panel | `{"problem": "What was broken"}` |
| Outcomes panel | `{"outcomes": ["Result one", "Result two"]}` |
| Note panel | `{"callout": "Text", "label": "To add"}` |
| Metrics | `{"metrics": [["80%", "label"], ...]}` |
| Cards | `{"cards": [["Title", "Body"], ...]}` |
| Table | `{"table": {"head": ["A", "B"], "rows": [["a", "b"]]}}` |
| Images | `{"images": "one" or "two" or "three" or "phones", "items": [["project/file.jpg", "Alt"]], "caption": "…"}` |
| Before / after | `{"compare": {"before": {"src": "…", "alt": "…", "phone": true}, "after": {…}}}` |
| Desktop + mobile | `{"devices": {"desktop": ["file.jpg", "Alt"], "mobile": [["file.jpg", "Alt"]]}}` |
| User flow | `{"flows": [{"label": "Before", "tone": "flow--before", "steps": ["Step", ["Step", "note"], {"branch": ["A", "B"]}, "!Highlighted"]}]}` |
| Layer diagram | `{"stack": [{"label": "Product", "items": [["Title", "Note", "Me"]]}]}` |
| Video | `{"video": [["file.mp4", "poster.jpg", "Caption"]]}` |
| Raw HTML | `{"html": "<div>…</div>", "caption": "…"}` |

`cover` and `hero` can be a single image path, or a list of phone screens to show as a row. About-page content lives under `site.about`.

## Structure
```
content/projects.json      All site and case study content
scripts/build.py           Generates index.html and work/*.html
index.html, about.html, work/*.html   Generated: don't edit by hand
css/tokens.css             Design tokens: colour, type, spacing, dark mode
css/styles.css             Layout and components
js/main.js                 Theme toggle, copy email, chapter nav, scroll reveal
assets/images/projects/    Images and videos for each project
assets/resume/Cecil-Campbell-Senior-UX-Designer-CV.pdf   Your CV (styled version, source in cv/cv.html)
materials/                 Source material (not needed to deploy)
```

## Figma case studies
Each project also has a slide-style Figma file in the "Cecil Design" team, laid out in the BetBridge style:
Grasp Pathways, Grasp Concepts, Tutorful Tutor Onboarding, Tutorful Instant Book, Experian UI Design, Experian Print and Experian Motion.

## Deploy (Netlify)
```sh
python3 scripts/package.py
```
This rebuilds the site and copies only the files it needs (about 24 MB) into `dist/`. It stops if any link or image is broken.

The live site (cecilcampbell.design) deploys from GitHub. Netlify runs that command on every push and publishes `dist/`.

1. Make changes on a branch and open a pull request.
2. Netlify adds a **Deploy Preview** link to the PR, so you can check the changes before they go live.
3. Merge the PR into `main`. Netlify then builds and publishes the live site automatically.

`main` is protected: changes only reach it through a pull request. Netlify Drop and CLI deploys to production are switched off.

`_headers` sets caching (CSS and JS are versioned, so they cache for a year) and basic security headers. `404.html` is the not-found page.
Once you know the live address, add `"url": "https://your-domain"` under `site` in `content/projects.json` and add an `assets/og-image.jpg` (1200×630) for link previews.
