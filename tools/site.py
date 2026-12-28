#!/usr/bin/env python3
"""Site tool for ahmedalbayati.com (repo iraqeng.github.io). Run from the repository root. See tools/README.md.

  python3 tools/site.py article paper.json [--pdf FILE]
  python3 tools/site.py news item.json [--image FILE]
  python3 tools/site.py check
"""
import datetime, glob, html, json, os, re, shutil, sys

BASE = 'https://ahmedalbayati.com/'
E = html.escape
CC = {
    'cc-by-4.0': ('Creative Commons Attribution (CC BY 4.0)', 'by/4.0'),
    'cc-by-3.0': ('Creative Commons Attribution (CC BY 3.0)', 'by/3.0'),
    'cc-by-nc-4.0': ('Creative Commons Attribution-NonCommercial (CC BY-NC 4.0)', 'by-nc/4.0'),
    'cc-by-nc-nd-4.0': ('Creative Commons Attribution-NonCommercial-NoDerivatives (CC BY-NC-ND 4.0)', 'by-nc-nd/4.0'),
    'cc-by-nc-nd-3.0': ('Creative Commons Attribution-NonCommercial-NoDerivs (CC BY-NC-ND 3.0)', 'by-nc-nd/3.0'),
}
BACK = '''<svg aria-hidden="true" class="lucide lucide-arrow-left" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" > <path d="m12 19-7-7 7-7" /> <path d="M19 12H5" /> </svg>'''
PDF = '''<svg aria-hidden="true" class="lucide lucide-file-text" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" > <path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z" /> <path d="M14 2v4a2 2 0 0 0 2 2h4" /> <path d="M10 9H8" /> <path d="M16 13H8" /> <path d="M16 17H8" /> </svg>'''
ARROW = '''<svg aria-hidden="true" class="lucide lucide-arrow-up-right" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" > <path d="M7 7h10v10" /> <path d="M7 17 17 7" /> </svg>'''

PUB = re.compile(r'(<ul class="pub" id="pub">)(.*?)(</ul>)', re.S)
NEWS = re.compile(r'(<section id="news".*?<ul>)(.*?)(</ul>)', re.S)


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


def page(title, head, body, kind):
    back = '<a class="back" href="index.html#%s">%s %s</a>' % (kind, BACK, kind.capitalize())
    main = f'<main id="main" class="article {kind}">{back}{body}</main>'
    return ('<!DOCTYPE html>\n<html lang="en" id="top">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{E(title)}</title>\n{head}' + read('tools/shell.html').replace('{{MAIN}}', main))


def names(au):
    n = [' '.join(reversed(a.split(', ', 1))) for a in au]
    return n[0] if len(n) == 1 else ', '.join(n[:-1]) + ' and ' + n[-1]


def article(d, pdf):
    need(d, 'title', 'authors', 'date', 'venue', 'topic', 'url' if d.get('url') and not pdf else 'doi')
    doi = re.sub(r'^https?://(dx\.)?doi\.org/', '', d.get('doi', ''))
    link, year = ('https://doi.org/' + doi if doi else d['url']), d['date'][:4]
    if not re.fullmatch(r'\d{4}(/\d\d/\d\d)?', d['date']):
        die('date must be YYYY or YYYY/MM/DD')
    if any(', ' not in a for a in d['authors']):
        die('authors must be written "Last, First"')
    cite = d['venue']
    if d.get('volume'):
        cite += f", {d['volume']}" + (f"({d['issue']})" if d.get('issue') else '')
    if d.get('pages'):
        cite += ', ' + d['pages'].replace('-', '–')
    href, line = link, E(cite) + ('. Conference paper' if d.get('conference') else '')
    label = d.get('link_label') or ('Publisher' if d.get('conference') else 'Journal')
    links = ''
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
        head = ''.join(f'<meta name="citation_{k}" content="{E(v)}">\n' for k, v in m) + f'<link rel="canonical" href="{BASE}{s}.html">'
        write(s + '.html', page(d['title'], head,
              f"<h1>{E(d['title'])}</h1>\n<p>{E(names(d['authors']))}</p>\n<p>{E(cite)}, {year}. <a href=\"{E(link)}\">{E(link)}</a></p>\n"
              f"<h2>Abstract</h2>\n<p>{E(d['abstract'])}</p>\n<p><a class=\"b\" href=\"{s}.pdf\">Download the PDF</a></p>\n<p>{note}</p>", 'publications'))
        href, free = s + '.html', True
        links = f'<a class="pdf" href="{s}.pdf" aria-label="Read PDF of {E(d["title"])}">{PDF} PDF</a>'
    elif free:
        links = '<span class="free">Open access</span>'
    h = read('index.html')
    if f'<option value="{d["topic"]}">' not in h:
        die('topic must be one of: ' + ', '.join(re.findall(r'data-topic="([^"]+)"', h)))
    li = (f'<li data-year="{year}" data-topic="{d["topic"]}" data-doi="{E(link)}"{" data-free" if free else ""}><span class="year">{year}</span>'
          f'<div><a class="titlelink" href="{E(href)}">{E(d["title"])}</a><p>{line}</p></div><div class="paperlinks">{links}<a href="{E(link)}">{label} {ARROW}</a></div></li>')
    m = PUB.search(h)
    items = re.findall(r'<li data-year=.*?</li>', m[2], re.S)
    same = lambda x: html.unescape(re.search(r'data-doi="([^"]*)"', x)[1]).lower() == link.lower()
    old = [x for x in items if same(x)]
    items = [x for x in items if not same(x)]
    n = next((k for k, x in enumerate(items) if int(re.search(r'data-year="(\d+)"', x)[1]) <= int(year)), len(items))
    items.insert(n, li)
    h = h[:m.start(2)] + ''.join(items) + h[m.end(2):]
    h = re.sub(r'\d+ selected papers', f'{len(items)} selected papers', h)
    sel = re.search(r'<select id="date".*?</select>', h, re.S)
    if f'value="{year}"' not in sel[0]:
        ys = sorted(set(re.findall(r'value="(\d{4})"', sel[0])) | {year}, reverse=True)
        first = sel[0][:sel[0].index('</option>') + 9]
        h = h.replace(sel[0], first + ''.join(f'<option value="{y}">{y}</option>' for y in ys) + '</select>')
    write('index.html', h)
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
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(image))
        im.thumbnail((1400, 1400))
        img = os.path.splitext(img)[0] + '.jpg'
        im.convert('RGB').save(img, quality=82, optimize=True)  # also drops location data
        fig = f'\n<figure><img src="{img}" alt="{E(d["image_alt"])}">' + (f'<figcaption>{E(d["image_caption"])}</figcaption>' if d.get('image_caption') else '') + '</figure>'
    links = ''
    if d.get('links'):
        links = '\n<h2>Links</h2>\n<ul>' + ''.join(f'<li><a href="{E(l["url"])}">{E(l["text"])}</a></li>' for l in d['links']) + '</ul>'
    paras = [f'<p>{E(p)}</p>' for p in d['paragraphs']]
    write(f, page(d['title'], f'<meta name="description" content="{E(d["summary"])}">\n<link rel="canonical" href="{BASE}{f}">\n',
          f'<p>News, {shown}</p>\n<h1>{E(d["title"])}</h1>\n' + paras[0] + fig + '\n' + '\n'.join(paras[1:]) + links +
          '\n<h2>Contact</h2>\n<p>Dr. Ahmed Al-Bayati, <a href="mailto:aalbayati@ltu.edu">aalbayati@ltu.edu</a></p>\n<p><a class="b" href="index.html">Visit the home page</a></p>', 'news'))
    h = read('index.html')
    sec = NEWS.search(h)
    items = [x for x in re.findall(r'<li>.*?</li>', sec[2], re.S) if f'href="{f}"' not in x]
    items.append(f'<li><time datetime="{d["date"]}">{shown}</time><a href="{f}">{E(d["title"])}{ARROW}</a></li>')
    items.sort(key=lambda x: re.search(r'datetime="([^"]+)"', x)[1], reverse=True)
    write('index.html', h[:sec.start(2)] + '\n' + '\n'.join(items) + '\n' + h[sec.end(2):])
    print('news added:', d['title'])


def check():
    bad = []
    pages = sorted(glob.glob('*.html'))
    google = [p for p in pages if p.startswith('google')]
    pages = [p for p in pages if p not in google]
    for p in pages:
        h = read(p)
        for u in set(re.findall(r'(?:href|src)="([^"#:]+)"', h)):
            if not os.path.exists(html.unescape(u).split('?')[0]):
                bad.append(f'{p}: missing file {u}')
        for t in re.findall(r'<img [^>]*src="(?!data:)([^"]+)"', h):
            if os.path.exists(t) and os.path.getsize(t) > 700_000:
                bad.append(f'{p}: picture {t} is over 700 KB, make it smaller')
        m = re.search(r'citation_pdf_url" content="([^"]+)"', h)
        if m and not os.path.exists(m[1].replace(BASE, '')):
            bad.append(f'{p}: citation_pdf_url has no file')
        if m and ('citation_title' not in h or 'citation_author' not in h or 'citation_publication_date' not in h):
            bad.append(f'{p}: Google Scholar tags incomplete')
    h = read('index.html')
    for p in pages:
        if p != 'index.html' and f'href="{p}"' not in h:
            bad.append(f'{p}: not linked from the home page')
    n = len(re.findall(r'<li data-year=', PUB.search(h)[2]))
    if n < 79:
        bad.append(f'home page lists only {n} papers; it had 79')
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
