#!/usr/bin/env python3
"""Turn an accepted manuscript (Word) into the PDF that the website may post.

python3 tools/manuscript.py paper.json out.pdf

paper.json holds the same keys as for `site.py article` (title, authors, date, venue, volume,
issue, pages, doi), plus:
  "manuscript": "main.docx"            the author's final draft after peer review
  "extras": ["tables.docx", "fig1.pdf"]  tables and figures kept in separate files, in order
  "copyright_year": 2019
  "equations": ["\\\\frac{a}{b}", ...]   LaTeX for every Word equation, in order (needed if the draft has any)
It removes line numbers, highlights, emails, phone numbers and "Insert Table 1" lines, puts a cover
page with the citation, DOI and publisher notice first, and prints the license_note for site.py.
Only ASCE (10.1061) and Elsevier (10.1016) papers: their rules allow this. Look at every page afterwards.
Needs: LibreOffice, pdflatex and pdftoppm (equations), python-docx, pypdf, reportlab.
"""
import json, os, re, subprocess, sys, tempfile
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from pypdf import PdfReader, PdfWriter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from xml.sax.saxutils import escape

CONTACT = re.compile(r'\s*;?\s*(PH|FAX|Tel|Phone)[:.]?\s*\(?\d{3}\)?\s*[\d-]+|[;.,]?\s*[Ee]-?mail:\s*\S+@\S+', re.I)
W = tempfile.mkdtemp()


def die(m):
    sys.exit('ERROR: ' + m)


def full(p):
    return ''.join(t.text or '' for t in p._p.iter(qn('w:t')))


def equations(d, tex):
    ms = list(d.element.iter(qn('m:oMath')))
    if not ms:
        return
    if len(tex) != len(ms):
        die(f'the draft has {len(ms)} Word equations but "equations" lists {len(tex)}: ' +
            ' | '.join(''.join(t.text or '' for t in m.iter(qn('m:t'))) for m in ms))
    for i, (m, t) in enumerate(zip(ms, tex)):
        f = f'{W}/e{i}'
        open(f + '.tex', 'w').write(r'\documentclass[border=1pt,12pt]{standalone}\usepackage{amsmath,amssymb}\begin{document}$\displaystyle ' + t + r'$\end{document}')
        subprocess.run(['pdflatex', '-interaction=batchmode', '-output-directory', W, f + '.tex'], capture_output=True)
        subprocess.run(['pdftoppm', '-r', '600', '-png', '-singlefile', f + '.pdf', f], check=True)
        box = PdfReader(f + '.pdf').pages[0].mediabox
        node = d.paragraphs[0].add_run()
        node.add_picture(f + '.png', width=Pt(float(box.width)), height=Pt(float(box.height)))
        node = node._r
        if float(box.height) < 18:
            pos = OxmlElement('w:position'); pos.set(qn('w:val'), '-6'); node.get_or_add_rPr().append(pos)
        wrap = m.getparent()
        if wrap.tag == qn('m:oMathPara'):
            wrap.addprevious(node)
            m.getparent().remove(m)
            if not len(wrap.findall(qn('m:oMath'))):
                wrap.getparent().remove(wrap)
        else:
            m.addprevious(node); wrap.remove(m)


def clean(src, main, tex):
    d = Document(src)
    if list(d.element.iter(qn('w:ins'), qn('w:del'))) or any('comments' in str(r.reltype) for r in d.part.rels.values()):
        die(src + ' still has tracked changes or comments')
    for x in list(d.element.iter(qn('w:lnNumType'), qn('w:highlight'))):
        x.getparent().remove(x)
    if main:
        equations(d, tex)
        for t in d.tables:
            if len(t.rows) < 25:
                for row in t.rows[:-1]:
                    for c in row.cells:
                        for p in c.paragraphs:
                            p.paragraph_format.keep_with_next = True
        for p in d.paragraphs[:16]:
            s = full(p); n = CONTACT.sub('', s).rstrip(' ;,')
            if '@' in s or CONTACT.search(s):
                keep, at = len(os.path.commonprefix([s, n])), 0
                for t in p._p.iter(qn('w:t')):
                    v = t.text or ''; t.text = v[:max(0, keep - at)]; at += len(v)
        for p in list(d.paragraphs):
            if re.fullmatch(r'\s*[<\[(]?(Insert )?(Fig\.|Figure|Table) \d+( here)?[>\])]?\.?\s*', full(p)) and '<w:drawing' not in p._p.xml:
                p._p.getparent().remove(p._p)
    f = f'{W}/{len(os.listdir(W))}.docx'
    d.save(f)
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', W, f], capture_output=True)
    return f[:-5] + '.pdf'


def cover(j, f):
    names = [' '.join(reversed(a.split(', ', 1))) for a in j['authors']]
    who = names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]
    doi = j['doi']; url = 'https://doi.org/' + doi
    cite = j['venue'] + (f" {j['volume']}" if j.get('volume') else '') + (f" ({j['issue']})" if j.get('issue') else '')
    cite += (': ' if j.get('volume') else ', ') + j['pages'].replace('-', '–')
    y = j.get('copyright_year') or j['date'][:4]
    if doi.startswith('10.1061/'):
        at = 'https://ascelibrary.org/doi/' + doi
        note = (f'© {y} American Society of Civil Engineers. This material may be downloaded for personal use only. Any other use requires '
                f'prior permission of the American Society of Civil Engineers. This material may be found at {at}.')
    elif doi.startswith('10.1016/'):
        at = 'https://creativecommons.org/licenses/by-nc-nd/4.0/'
        note = f'© {y}. This manuscript version is made available under the CC-BY-NC-ND 4.0 license: {at}'
    else:
        die('only ASCE and Elsevier manuscripts are handled; check the publisher rules first')
    blue = lambda s, u: escape(s).replace(escape(u), f'<link href="{escape(u)}" color="#0b4f86">{escape(u)}</link>')
    st = lambda size, lead, after, font='Times-Roman': ParagraphStyle('x', fontName=font, fontSize=size, leading=lead, spaceAfter=after)
    own = 'author’s' if len(names) == 1 else 'authors’'
    SimpleDocTemplate(f, pagesize=(612, 792), leftMargin=80, rightMargin=80, topMargin=60).build([
        Spacer(1, 60), Paragraph(escape(j['title']), st(21, 27, 16, 'Times-Bold')), Paragraph(escape(who), st(13, 18, 26)),
        Paragraph(f'Accepted manuscript. This is the {own} final draft after peer review and before copyediting. The published version may differ.', st(11.5, 16, 14, 'Times-Bold')),
        Paragraph(blue(f"Published version: “{j['title']}.” {j['date'][:4]}. {cite}. {url}", url), st(11.5, 16, 14)),
        Paragraph(blue(note, at), st(11.5, 16, 0))])
    return f'The PDF is the accepted manuscript: the {own} final draft after peer review, before copyediting. ' + note, who


def main(src, out):
    j = json.load(open(src))
    note, who = cover(j, W + '/cover.pdf')
    parts = [clean(j['manuscript'], True, j.get('equations', []))]
    parts += [x if x.endswith('.pdf') else clean(x, False, []) for x in j.get('extras', [])]
    w = PdfWriter()
    for i, f in enumerate([W + '/cover.pdf'] + parts):
        for p in PdfReader(f).pages:
            if i and len(re.sub(r'[\W\d]', '', p.extract_text() or '')) < 3 and '/XObject' not in (p.get('/Resources') or {}):
                continue
            w.add_page(p)
    w.add_metadata({'/Title': j['title'], '/Author': who})
    w.write(out)
    t = subprocess.run(['pdftotext', out, '-'], capture_output=True, text=True).stdout
    bad = re.findall(r'\S+@\S+|(?i:reviewer #?\d|manuscript number|submitted to)', t)
    if bad:
        print('LOOK AT:', bad[:5])
    print(f'{out}: {len(w.pages)} pages, {os.path.getsize(out)} bytes\nlicense_note: {note}')
    return note


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
