# Adding papers and news

Run everything from the repository root, and finish with `python3 tools/site.py check`. It also rewrites `sitemap.xml`.

## Paper

`python3 tools/site.py article paper.json --pdf paper.pdf`

```json
{"slug": "short-name-2026", "title": "Sentence case title", "authors": ["Al-Bayati, Ahmed Jalil", "Last, First"],
 "date": "2026/10/26", "venue": "Safety", "volume": "12", "issue": "6", "pages": "141", "doi": "10.3390/safety12060141",
 "topic": "traffic", "abstract": "Copied exactly from the paper", "license": "cc-by-4.0"}
```

- `topic`: culture, ptd, utilities, incidents, workers, management, technology, traffic, delivery, hispanic, cross
- `license`: cc-by-4.0, cc-by-3.0, cc-by-nc-4.0, cc-by-nc-nd-4.0, cc-by-nc-nd-3.0, or `permission` with a `license_note` stating the publisher's rule
- `conference`: true for a conference paper
- No open license: leave out `--pdf`. The paper is listed with a link only. Add `"open_access": true` if it is free at the publisher.
- No DOI: give `"url"` (the publisher's page) instead of `"doi"`, and `"link_label"` if the page is not the journal's.
- A paper already listed with the same DOI is replaced, not repeated.

## News

`python3 tools/site.py news item.json --image photo.jpg`

```json
{"slug": "award-2027", "title": "Headline", "date": "2027-01-15", "summary": "One sentence",
 "paragraphs": ["First", "Second"], "links": [{"text": "Source", "url": "https://example.org"}],
 "image_alt": "What the picture shows", "image_caption": "Optional"}
```

Page design: `academic.css`, `academic.js` and `tools/shell.html` (header and footer of every new page).

## Accepted manuscripts (Word files)

`python3 tools/manuscript.py paper.json out.pdf` turns the author's final Word draft into the PDF the site may post
(cover page with citation, DOI and publisher notice; no line numbers, emails or phone numbers). Then run
`python3 tools/site.py article paper.json --pdf out.pdf` with `"license": "permission"` and the printed `license_note`.
The keys are listed at the top of `tools/manuscript.py`. Look at every page before publishing.

## Collaboration map

Add the co-author's institution to `tools/collaborators.txt` (only where the published paper names it for a co-author, not for Dr. Al-Bayati himself), then:

`npm i --prefix /tmp/map d3-geo topojson-client topojson-simplify world-atlas@2 && node tools/map.mjs /tmp/map/node_modules`

## Visitor counter

`visits.js` is on every page and does nothing until `code` holds the GoatCounter account code. It counts page visits and clicks on PDF links.

## Subscription form

The `#subscribe` section stays hidden until `signup` in `academic.js` holds the MailerLite form address (`https://assets.mailerlite.com/jsonp/ACCOUNT/forms/FORM/subscribe`). MailerLite needs the fields last_name, job_title and work_type.
