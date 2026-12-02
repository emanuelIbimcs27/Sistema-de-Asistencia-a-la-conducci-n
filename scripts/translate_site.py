#!/usr/bin/env python3
"""Generate English HTML from the actual Spanish Jekyll build, never from summaries.
The original pages and shared assets are not edited. Run AFTER Jekyll and BEFORE Pages upload.
"""
import argparse
import html
import json
import re
import sqlite3
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from bs4 import BeautifulSoup, NavigableString, Comment, Doctype
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKIP = {"script", "style", "pre", "code", "kbd", "samp", "math", "textarea", "canvas", "iframe", "noscript", "template", "mjx-container"}
SKIP_CLASSES = {"math", "MathJax", "MathJax_Display", "katex", "highlight", "highlighter-rouge", "language-plaintext"}
# Keep LaTeX, URLs, identifiers, files and numerical tokens literally intact.
MATH = re.compile(r'(\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)|\$\$[\s\S]*?\$\$|(?<!\\)\$(?!\$)[^\n$]+?(?<!\\)\$)')
TOKENS = re.compile(r'(https?://[^\s<>]+|\b[\w.-]+\.(?:slx|m|py|onnx|mat|csv|json|ino|glb|ipt|ipynb|mp4|png|jpg|svg|pdf|zip|html|md)\b|\b[A-Za-z][A-Za-z0-9]*_[A-Za-z0-9_]+\b|(?<![\w])[-+−]?[0-9]+(?:[.,:/][0-9]+)*(?:[eE][-+]?[0-9]+)?(?:%)?)', re.I)
EXACT = {'Inicio':'Home','Documentación':'Documentation','Reporte':'Report','Repositorio GitHub':'GitHub repository','Volver arriba':'Back to top','Menú':'Menu','Buscar':'Search','Documentación creada con':'Documentation powered by','Proyecto terminal · Universidad Iberoamericana CDMX · 2026':'Capstone project · Universidad Iberoamericana Mexico City · 2026','Español':'Spanish','Seleccionar para ampliar.':'Select to enlarge.','Nota técnica':'Technical note','Limitación':'Limitation'}


def norm(path):
    if path.endswith('/index.html'):
        return path[:-10]
    return path or '/'


def site_file(site, path):
    rel = path.lstrip('/')
    return site / (rel + 'index.html' if path.endswith('/') else rel)


def ignored(tag):
    while tag and getattr(tag, 'name', None):
        if tag.name in SKIP or tag.get('translate') == 'no' or 'notranslate' in tag.get('class', []) or SKIP_CLASSES.intersection(tag.get('class', [])):
            return True
        # SVG geometry is unchanged; text labels are allowed to translate.
        tag = tag.parent
    return False


def core_has_prose(s):
    if not re.search(r'[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]', s):
        return False
    if re.fullmatch(r'(?:ADAS|QCAR|QCar|EKF|IMU|ICP|YOLOv8|ONNX|RGB|RGB-D|LiDAR|VICON|TCP|TCP/IP|HTTP|JSON|PI|PID|ISA|AEB|LKA|ACC|F1|CUDA|MATLAB|SLX|GLB|IPT|ESP32|ES|EN|OK|OFF)', s):
        return False
    if TOKENS.fullmatch(s):
        return False
    return True


class Engine:
    def __init__(self, db, dry_run=False):
        self.dry = dry_run
        self.conn = sqlite3.connect(db)
        self.conn.execute('CREATE TABLE IF NOT EXISTS translations (source TEXT PRIMARY KEY, target TEXT NOT NULL)')
        self.model = None
        self.new = 0
        self.hits = 0

    def setup(self):
        from argostranslate import package, translate
        if not any(p.from_code == 'es' and p.to_code == 'en' for p in package.get_installed_packages()):
            package.update_package_index()
            p = next((p for p in package.get_available_packages() if p.from_code == 'es' and p.to_code == 'en'), None)
            if not p:
                raise RuntimeError('No Spanish-to-English model found in Argos package index.')
            package.install_from_path(p.download())
        langs = {l.code:l for l in translate.get_installed_languages()}
        self.model = langs['es'].get_translation(langs['en'])

    def raw(self, s):
        if not core_has_prose(s):
            return s
        if s in EXACT:
            return EXACT[s]
        if self.dry:
            return s
        cached = self.conn.execute('SELECT target FROM translations WHERE source=?', (s,)).fetchone()
        if cached is not None:
            self.hits += 1
            return cached[0]
        if self.model is None:
            self.setup()
        result = self.model.translate(s).strip()
        if not result:
            raise RuntimeError('Translation returned empty content.')
        self.conn.execute('INSERT OR REPLACE INTO translations VALUES (?,?)', (s, result))
        self.new += 1
        if self.new % 40 == 0:
            self.conn.commit()
        return result

    def plain(self, s):
        if not s.strip():
            return s
        if s.strip() in EXACT:
            return s[:len(s)-len(s.lstrip())] + EXACT[s.strip()] + s[len(s.rstrip()):]
        # Keep whitespace at the ends of inline HTML text nodes.
        m = re.fullmatch(r'(\s*)(.*?)(\s*)', s, re.S)
        left, core, right = m.groups()
        if not core_has_prose(core):
            return s
        if len(core)>850:
            cut = max(core.rfind('. ', 0, 850), core.rfind('; ', 0, 850))
            if cut < 250:
                cut = core.rfind(' ', 0, 850)
            if cut < 1:
                return s  # unbroken identifiers/base64, not natural-language prose
            return left + self.plain(core[:cut+1]) + self.plain(core[cut+1:]) + right
        result = self.raw(core)
        # If the translator changed numbers or file identifiers, translate surrounding
        # text separately rather than accepting corrupted engineering parameters.
        if TOKENS.findall(result) != TOKENS.findall(core):
            parts = TOKENS.split(core)
            result = ''.join(p if i % 2 else self.plain_unprotected(p) for i,p in enumerate(parts))
        return left + result + right

    def plain_unprotected(self, text):
        m = re.fullmatch(r'(\s*)(.*?)(\s*)', text, re.S)
        left, core, right = m.groups()
        if not core_has_prose(core):
            return text
        result = self.raw(core)
        # A spurious numerical value is never accepted in protected prose.
        if TOKENS.findall(result) != TOKENS.findall(core):
            return text
        return left + result + right

    def text(self, s):
        return ''.join(p if i % 2 else self.plain(p) for i,p in enumerate(MATH.split(s)))

    def close(self):
        self.conn.commit()
        self.conn.close()


def rewrite_url(value, source, base, mapping):
    if not value or value.startswith(('#','data:','javascript:','mailto:','tel:','blob:','//')):
        return value
    p = urlsplit(value)
    if p.scheme or p.netloc:
        return value
    resolved = urlsplit(urljoin(base + source, value))
    path = resolved.path
    if base and not (path == base or path.startswith(base + '/')):
        return value
    short = norm(path[len(base):] if base else path)
    new = mapping.get(short)
    # Non-page relative resources now refer to their original location.
    return urlunsplit(('', '', base+new if new else path, resolved.query, resolved.fragment))


def counts(soup):
    return {tag: len(soup.find_all(tag)) for tag in ('h1','h2','h3','h4','h5','h6','table','tr','td','th','figure','img','iframe','video','source','pre','code','a','svg','script','style')}


def build_page(original, row, mapping, titles, base, engine):
    soup = BeautifulSoup(original, 'html.parser')
    before = counts(soup)
    protected = [tag.decode_contents() for tag in soup.find_all(['pre','code','script','math','style']) if tag.get('id') != 'jtd-nav-activation']
    source, target = row['es'], row['en']
    # Use the actual Spanish sidebar and breadcrumbs (same structure). Menu labels use
    # established translations rather than translating individual fragments.
    for a in soup.select('.nav-list-link, .breadcrumb-nav a'):
        raw = urlsplit(urljoin(base+source, a.get('href',''))).path
        key = norm(raw[len(base):] if raw.startswith(base) else raw)
        if key in titles and not a.find():
            a.string = titles[key]
            a['translate'] = 'no'
    for text in list(soup.find_all(string=True)):
        if isinstance(text, (Comment,Doctype)) or ignored(text.parent):
            continue
        old = str(text)
        new = engine.text(old)
        if new != old:
            text.replace_with(NavigableString(new))
    for tag in soup.find_all(True):
        if not ignored(tag):
            for attr in ('alt','title','aria-label','placeholder'):
                if isinstance(tag.get(attr), str):
                    tag[attr] = engine.text(tag[attr])
        for attr in ('href','src','poster','data','action'):
            if isinstance(tag.get(attr),str) and tag.name not in ('use',):
                if tag.name == 'link' and 'canonical' in tag.get('rel',[]):
                    continue
                tag[attr] = rewrite_url(tag[attr],source,base,mapping)
        if isinstance(tag.get('srcset'), str) and 'data:' not in tag['srcset']:
            items=[]
            for item in tag['srcset'].split(','):
                parts=item.strip().split()
                if parts:
                    parts[0]=rewrite_url(parts[0],source,base,mapping)
                    items.append(' '.join(parts))
            tag['srcset']=', '.join(items)
    soup.html['lang'] = 'en'
    soup.html.attrs.pop('data-adas-lang',None)
    if soup.title:
        soup.title.string = row['title']+' | ADAS · QCar 1'
    for switch in soup.select('.adas-lang-switch'):
        switch['aria-label']='Language'
        for a in switch.find_all('a'):
            if a.get('hreflang')=='es':
                a['href']=base+source
                a.attrs.pop('aria-current',None)
            elif a.get('hreflang')=='en':
                a['href']=base+target
                a['aria-current']='true'
                a['title']='English (automatic translation)' 
    for script in soup.find_all('script',src=True):
        if urlsplit(script['src']).path.endswith('/assets/js/just-the-docs.js'):
            script['src']=script['src'].replace('just-the-docs.js','just-the-docs-en.js')
    # Activation CSS references Spanish hrefs. Keep all other inline styles untouched.
    activation=soup.find('style',id='jtd-nav-activation')
    if activation and activation.string:
        css=str(activation.string)
        for es,en in mapping.items():
            for q in ('"',"'"):
                css=css.replace(q+base+es+q,q+base+en+q)
        activation.string=css
    for canonical in soup.select('link[rel="canonical"]'):
        href=canonical.get('href',''); p=urlsplit(href)
        canonical['href']=urlunsplit((p.scheme,p.netloc,base+target,'',''))
    for meta in soup.select('meta[property="og:url"]'):
        p=urlsplit(meta.get('content','')); meta['content']=urlunsplit((p.scheme,p.netloc,base+target,'',''))
    for meta in soup.select('meta[property="og:title"],meta[name="twitter:title"]'):
        meta['content']=row['title']
    for meta in soup.select('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]'):
        if meta.get('content'): meta['content']=engine.text(meta['content'])
    for meta in soup.select('meta[property="og:locale"]'):
        meta['content']='en_US'
    # This check proves structural counts; original images/code/formulas are not regenerated.
    after = counts(soup)
    if before != after or counts(BeautifulSoup(str(soup), 'html.parser')) != before:
        raise RuntimeError(f'Structural mismatch {source}: {before} vs {after}')
    now_protected = [tag.decode_contents() for tag in soup.find_all(['pre','code','script','math','style']) if tag.get('id')!='jtd-nav-activation']
    if protected != now_protected:
        raise RuntimeError(f'Protected code/math changed: {source}')
    return soup,before


def search_entries(soup,row,base):
    main=soup.select_one('#main-content') or soup.select_one('.main-content') or soup.find('main')
    if not main:
        raise RuntimeError('Cannot find main content: '+row['es'])
    section=row['title']; fragment=''; pieces=[]; output=[]
    def flush():
        content=' '.join(' '.join(pieces).split())
        if content or not output:
            output.append({'doc':html.escape(row['title']), 'title':html.escape(section), 'content':html.escape(content), 'url':base+row['en']+fragment,'relUrl':base+row['en']})
    # Walk in document order, indexing each heading with its following prose.
    for node in main.descendants:
        if getattr(node,'name',None) in ('h1','h2','h3') and node.get('id'):
            if pieces: flush()
            section=node.get_text(' ',strip=True); fragment='#'+node['id']; pieces=[]
        elif isinstance(node,NavigableString) and not isinstance(node,Comment) and not ignored(node.parent):
            if node.strip(): pieces.append(str(node).strip())
    flush()
    return output


def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('--site',default='_site');ap.add_argument('--baseurl',default='')
    ap.add_argument('--map',default=str(ROOT/'_data/adas_languages.yml'))
    ap.add_argument('--cache-dir',default=str(ROOT/'.adas-translation-cache'))
    ap.add_argument('--dry-run',action='store_true',help='Structural test only. Does NOT produce translated pages.')
    args=ap.parse_args();site=Path(args.site);base=args.baseurl.rstrip('/')
    cache=Path(args.cache_dir);cache.mkdir(parents=True,exist_ok=True)
    rows=yaml.safe_load(Path(args.map).read_text(encoding='utf-8'))
    mapping={r['es']:r['en'] for r in rows};titles={r['es']:r['title'] for r in rows}
    if len(mapping)!=len(rows) or len(set(mapping.values()))!=len(rows):
        raise RuntimeError('Duplicate language routes')
    for row in rows:
        if not site_file(site,row['es']).is_file():
            raise FileNotFoundError(f"Missing compiled Spanish page: {row['es']}")
    js=site/'assets/js/just-the-docs.js'; js_text=js.read_text(encoding='utf-8')
    if 'search-data.json' not in js_text:
        raise RuntimeError('Unexpected Just the Docs search implementation: inspect generated JS.')
    engine=Engine(cache/'translations.sqlite3',args.dry_run)
    report=[];index=[]
    try:
        for i,row in enumerate(rows,1):
            original=site_file(site,row['es']).read_text(encoding='utf-8')
            soup,stats=build_page(original,row,mapping,titles,base,engine)
            if not args.dry_run:
                out=site_file(site,row['en']);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(str(soup),encoding='utf-8')
            index.extend(search_entries(soup,row,base))
            report.append({'spanish':row['es'],'english':row['en'],'structural_counts':stats,'status':'structure verified' if args.dry_run else 'generated'})
            engine.conn.commit()
            print(f'[{i}/{len(rows)}] {row["es"]} -> {row["en"]} | new translations: {engine.new} | cache hits: {engine.hits}',flush=True)
        if not args.dry_run:
            js.with_name('just-the-docs-en.js').write_text(js_text.replace('search-data.json','search-data-en.json'),encoding='utf-8')
            js.with_name('search-data-en.json').write_text(json.dumps({str(i):x for i,x in enumerate(index)},ensure_ascii=False),encoding='utf-8')
    finally:
        (cache/'report.json').write_text(json.dumps({'mode':'dry-run' if args.dry_run else 'translation','completed_pages':len(report),'expected_pages':len(rows),'pages':report,'new_texts':engine.new,'cached_texts':engine.hits},ensure_ascii=False,indent=2),encoding='utf-8')
        engine.close()

if __name__=='__main__':
    run()
