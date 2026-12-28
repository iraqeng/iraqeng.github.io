#!/usr/bin/env python3
"""Site tool for iraqeng.github.io. Run from the repository root. See tools/README.md.

  python3 tools/site.py article paper.json [--pdf FILE]
  python3 tools/site.py news item.json [--image FILE]
  python3 tools/site.py check
"""
import datetime, glob, html, json, os, re, shutil, sys

BASE = 'https://iraqeng.github.io/'
E = html.escape
CC = {
    'cc-by-4.0': ('Creative Commons Attribution (CC BY 4.0)', 'by/4.0'),
    'cc-by-3.0': ('Creative Commons Attribution (CC BY 3.0)', 'by/3.0'),
    'cc-by-nc-4.0': ('Creative Commons Attribution-NonCommercial (CC BY-NC 4.0)', 'by-nc/4.0'),
    'cc-by-nc-nd-4.0': ('Creative Commons Attribution-NonCommercial-NoDerivatives (CC BY-NC-ND 4.0)', 'by-nc-nd/4.0'),
    'cc-by-nc-nd-3.0': ('Creative Commons Attribution-NonCommercial-NoDerivs (CC BY-NC-ND 3.0)', 'by-nc-nd/3.0'),
}
STYLE = ('<style>body{margin:0;font:18px/1.65 Overpass,"Segoe UI",Arial,sans-serif;color:#1d1714;background:#fff}'
         'header{background:#1257a6;padding:16px}header a{color:#fff;font-weight:600}main{max-width:760px;margin:0 auto;padding:32px 16px 64px}'
         'h1{font-size:34px;line-height:1.2}a{color:#1257a6}.b{display:inline-block;background:#1257a6;color:#fff;padding:10px 20px;'
         'border-radius:4px;text-decoration:none;font-weight:600}img{display:block;max-width:100%;height:auto}figure{margin:28px 0}'
         'figcaption{font-size:15px;color:#5f534c;margin-top:8px}</style>')


def read(p):
    return open(p, encoding='utf-8').read()


def write(p, s):
    open(p, 'w', encoding='utf-8').write(s)


def die(m):
    sys.exit('ERROR: ' + m)


def need(d, *keys):
    for k in keys:
        if not d.get(k):
            die(f'"{k}" is missing')


def slug_ok(s):
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', s):
        die('slug must be lower case letters, digits and hyphens')


def page(title, head, body):
    return (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{E(title)}</title>\n{head}{STYLE}\n</head>\n<body>\n'
            f'<header><a href="index.html">Dr. Ahmed Al-Bayati</a></header>\n<main>\n{body}\n</main>\n</body>\n</html>\n')


def names(au):
    n = [' '.join(reversed(a.split(', ', 1))) for a in au]
    return n[0] if len(n) == 1 else ', '.join(n[:-1]) + ' and ' + n[-1]


def article(d, pdf):
    need(d, 'title', 'authors', 'date', 'venue', 'topic', 'doi')
    doi = re.sub(r'^https?://(dx\.)?doi\.org/', '', d['doi'])
    link, year = 'https://doi.org/' + doi, d['date'][:4]
    if not re.fullmatch(r'\d{4}(/\d\d/\d\d)?', d['date']):
        die('date must be YYYY or YYYY/MM/DD')
    if any(', ' not in a for a in d['authors']):
        die('authors must be written "Last, First"')
    cite = d['venue']
    if d.get('volume'):
        cite += f", {d['volume']}" + (f"({d['issue']})" if d.get('issue') else '')
    if d.get('pages'):
        cite += ', ' + d['pages'].replace('-', '–')
    href, line = link, E(cite) + '.'
    if d.get('conference'):
        line += ' Conference paper.'
    free = bool(d.get('open_access'))
    if pdf:
        need(d, 'slug', 'abstract', 'license')
        slug_ok(d['slug'])
        lic = d['license']
        if lic in CC:
            note = f'Shared under the <a href="https://creativecommons.org/licenses/{CC[lic][1]}/">{CC[lic][0]}</a> license.'
        elif lic == 'permission' and d.get('license_note'):
            note = E(d['license_note'])
        else:
            die(f'license "{lic}" does not allow posting the PDF; run without --pdf to list the link only')
        if open(pdf, 'rb').read(5) != b'%PDF-':
            die('not a PDF')
        if os.path.getsize(pdf) > 5_000_000:
            die('PDF is over 5 MB, which Google Scholar does not index; run without --pdf')
        s = d['slug']
        if os.path.abspath(pdf) != os.path.abspath(s + '.pdf'):
            shutil.copyfile(pdf, s + '.pdf')
        m = [('title', d['title'])] + [('author', a) for a in d['authors']] + [('publication_date', d['date']),
             ('conference_title' if d.get('conference') else 'journal_title', d['venue'])]
        m += [(k, d[k]) for k in ('volume', 'issue') if d.get(k)]
        if d.get('pages'):
            p = re.split('[-–]', d['pages'])
            m += [('firstpage', p[0])] + ([('lastpage', p[1])] if len(p) > 1 else [])
        m += [('doi', doi), ('pdf_url', BASE + s + '.pdf')]
        head = ''.join(f'<meta name="citation_{k}" content="{E(v)}">\n' for k, v in m)
        write(s + '.html', page(d['title'], head,
              f"<h1>{E(d['title'])}</h1>\n<p>{E(names(d['authors']))}</p>\n<p>{E(cite)}, {year}. <a href=\"{E(link)}\">{E(link)}</a></p>\n"
              f"<h2>Abstract</h2>\n<p>{E(d['abstract'])}</p>\n<p><a class=\"b\" href=\"{s}.pdf\">Download the PDF</a></p>\n<p>{note}</p>"))
        href, free = s + '.html', True
        line += f' <a href="{s}.pdf">Free PDF</a>, <a href="{E(link)}">{"publisher" if d.get("conference") else "journal"} page</a>'
    elif free:
        line += ' Open access at the publisher'
    li = f'<li data-y="{year}"{" data-free" if free else ""}><b>{year}</b><div><a href="{E(href)}">{E(d["title"])}</a><p class="mute">{line}</p></div></li>'
    rows = read('index.html').split('\n')
    old = [r for r in rows if r.startswith('<li data-') and f'doi.org/{doi.lower()}"' in html.unescape(r).lower()]
    rows = [r for r in rows if r not in old]
    start = [i for i, r in enumerate(rows) if f'class="tp" data-t="{d["topic"]}"' in r]
    if len(start) != 1:
        die('topic must be one of: ' + ', '.join(re.findall(r'class="tp" data-t="([^"]+)"', '\n'.join(rows))))
    i = start[0] + 1
    while rows[i].startswith('<li') and int(re.search(r'data-y="(\d+)"', rows[i])[1]) > int(year):
        i += 1
    rows.insert(i, li)
    write('index.html', '\n'.join(rows))
    print(('replaced' if old else 'added'), 'under', d['topic'] + ':', d['title'])


def news(d, image):
    need(d, 'slug', 'title', 'date', 'summary', 'paragraphs')
    slug_ok(d['slug'])
    day = datetime.date.fromisoformat(d['date'])
    shown = f'{day:%B} {day.day}, {day.year}'
    f = f"news-{d['slug']}.html"
    fig = ''
    if image:
        need(d, 'image_alt')
        img = f"news-{d['slug']}{os.path.splitext(image)[1].lower()}"
        shutil.copyfile(image, img)
        fig = f'\n<figure><img src="{img}" alt="{E(d["image_alt"])}">' + (f'<figcaption>{E(d["image_caption"])}</figcaption>' if d.get('image_caption') else '') + '</figure>'
    links = ''
    if d.get('links'):
        links = '\n<h2>Links</h2>\n<ul>' + ''.join(f'<li><a href="{E(l["url"])}">{E(l["text"])}</a></li>' for l in d['links']) + '</ul>'
    paras = [f'<p>{E(p)}</p>' for p in d['paragraphs']]
    write(f, page(d['title'], f'<meta name="description" content="{E(d["summary"])}">\n<link rel="canonical" href="{BASE}{f}">\n',
          f'<p>News, {shown}</p>\n<h1>{E(d["title"])}</h1>\n' + paras[0] + fig + '\n' + '\n'.join(paras[1:]) + links +
          '\n<h2>Contact</h2>\n<p>Dr. Ahmed Al-Bayati, <a href="mailto:aalbayati@ltu.edu">aalbayati@ltu.edu</a></p>\n<p><a class="b" href="index.html">Visit the home page</a></p>'))
    h = read('index.html')
    sec = re.search(r'(<section class="band" id="news"[^>]*><h2>News</h2>)(.*?)(</section>)', h, re.S)
    items = re.findall(r'<p class="mute">.*?</h3>', sec[2], re.S)
    items = [x for x in items if f'href="{f}"' not in x]
    items.append(f'<p class="mute">{shown}</p><h3 style="font-size:21px;max-width:36em"><a href="{f}">{E(d["title"])}</a></h3>')
    key = lambda x: datetime.datetime.strptime(re.search(r'<p class="mute"[^>]*>(.*?)</p>', x)[1], '%B %d, %Y')
    items = [x.replace(' style="margin-top:24px"', '') for x in items]
    items.sort(key=key, reverse=True)
    items = [x if n == 0 else x.replace('<p class="mute">', '<p class="mute" style="margin-top:24px">', 1) for n, x in enumerate(items)]
    write('index.html', h[:sec.start(2)] + ''.join(items) + h[sec.end(2):])
    print('news added:', d['title'])


def check():
    bad = []
    pages = sorted(glob.glob('*.html'))
    google = [p for p in pages if p.startswith('google')]
    pages = [p for p in pages if p not in google]
    for p in pages:
        h = read(p)
        for u in set(re.findall(r'(?:href|src)="([^"#:]+)"', h)):
            if not os.path.exists(html.unescape(u)):
                bad.append(f'{p}: missing file {u}')
        m = re.search(r'citation_pdf_url" content="([^"]+)"', h)
        if m and not os.path.exists(m[1].replace(BASE, '')):
            bad.append(f'{p}: citation_pdf_url has no file')
        if m and ('citation_title' not in h or 'citation_author' not in h or 'citation_publication_date' not in h):
            bad.append(f'{p}: Google Scholar tags incomplete')
    h = read('index.html')
    for p in pages:
        if p != 'index.html' and f'href="{p}"' not in h:
            bad.append(f'{p}: not linked from the home page')
    n = len(re.findall(r'^<li data-', h, re.M))
    if n < 43:
        bad.append(f'home page lists only {n} papers; it had 43')
    urls = [''] + [p for p in pages if p != 'index.html'] + sorted(glob.glob('*.pdf'))
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          ''.join(f'<url><loc>{BASE}{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    print(f'{n} papers, {len(pages)} pages, {len(glob.glob("*.pdf"))} PDFs; sitemap.xml written')
    if bad:
        die('\n  '.join(['problems found'] + bad))
    print('OK')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not os.path.exists('index.html'):
        die('run from the repository root')
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    if a[:1] == ['article'] and len(a) > 1:
        article(json.load(open(a[1], encoding='utf-8')), opt('--pdf'))
    elif a[:1] == ['news'] and len(a) > 1:
        news(json.load(open(a[1], encoding='utf-8')), opt('--image'))
    elif a[:1] == ['check']:
        check()
    else:
        sys.exit(__doc__)
