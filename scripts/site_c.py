"""erditech.com direction C (split) page chrome for the generated database pages.
Generated from the erditech.com design build (site-rebuild-20261206/erditech/c); edit there and re-vendor.
build_views.write() passes every generated HTML page through apply()."""


FONTS = ('<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/erdi-sans.woff2" crossorigin>\n')

FONT_FACE = ('@font-face{font-family:"Geist";src:url("/assets/fonts/erdi-sans.woff2") format("woff2");font-weight:400 600;font-style:normal;font-display:swap}'
             '@font-face{font-family:"Geist Mono";src:url("/assets/fonts/erdi-mono.woff2") format("woff2");font-weight:400 500;font-style:normal;font-display:swap}')

LOGO = '<img src="/assets/img/erdi-logo.webp" alt="ERDI LASER" width="674" height="96">'

NAV_LINKS = [
    ('/#modules', 'Modules'),
    ('/#tools', 'Open tools'),
    ('/laser-rangefinder-module-database/', 'Database'),
    ('https://community.erditech.com/', 'Community'),
    ('/#company', 'Company'),
]


def header(current=''):
    items = ''.join(f'<li><a href="{h}"{" aria-current=page" if h == current else ""}>{t}</a></li>' for h, t in NAV_LINKS)
    items_m = ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV_LINKS + [('/#faq', 'Questions'), ('/#zh', '中文')])
    return f'''<header class="hd" id="top">
  <a class="hd-brand" href="/" aria-label="ERDI TECH home">{LOGO}<span>ERDI TECH LTD</span></a>
  <nav class="hd-nav" aria-label="Main"><ul>{items}<li><a href="/#zh" lang="zh-CN">中文</a></li></ul></nav>
  <a class="btn btn-blue hd-cta" href="https://erdilrf.com/contact/">Get a quote</a>
  <a class="hd-q" href="https://erdilrf.com/contact/">Quote</a>
  <details class="hd-menu"><summary aria-label="Menu"><span></span>Menu</summary>
    <ul>{items_m}<li><a class="btn btn-blue" href="https://erdilrf.com/contact/">Get a quote</a></li></ul>
  </details>
</header>
'''


FOOTER = '''<footer class="ft">
  <div class="ft-top">
    <div class="ft-l">
      <p class="ft-mark">ERDI TECH</p>
      <p>Laser rangefinder modules, 905 nm and 1535 nm. Catalog, prices and orders: <a href="https://erdilrf.com/">erdilrf.com</a></p>
      <p class="ft-direct mono"><a href="mailto:tommy@erdimail.com">tommy@erdimail.com</a><a href="https://wa.me/8613308195790">WhatsApp +86 133 0819 5790</a></p>
    </div>
    <div class="ft-r">
      <ul class="ft-cols">
        <li><span class="ft-h">Open tools</span><a href="/lrf-uart-protocol-decoder/">UART decoder</a><a href="/laser-rangefinder-module-database/">Module database</a><a href="/laser-rangefinder-module-database/guides/">Selection guides</a><a href="https://github.com/ErdiTech">GitHub</a></li>
        <li><span class="ft-h">Company</span><a href="https://erdilrf.com/erdi-laser/">ERDI LASER</a><a href="https://erdilrf.com/erdi-tech/">About ERDI TECH</a><a href="https://erdilrf.com/zh/erdi-laser/" lang="zh-CN">铒迪激光</a><a href="https://erdilrf.com/zh/erdi-tech/" lang="zh-CN">铒迪科技</a></li>
        <li><span class="ft-h">Help</span><a href="https://community.erditech.com/">Engineering community</a><a href="https://erdilrf.com/oem/">OEM &amp; volume tiers</a><a href="https://erdilrf.com/how-to-buy/">How to buy</a><a href="https://erdilrf.com/contact/">Get a quote</a></li>
      </ul>
    </div>
  </div>
  <div class="ft-legal"><span>© 2026–2027 ERDI TECH LTD · Chengdu, China</span><span>Found a bug in the tools? Open an issue on <a href="https://github.com/ErdiTech">GitHub</a>.</span><span><a href="https://erdilrf.com/privacy-policy/">Privacy policy</a> · <a href="https://erdilrf.com/terms/">Terms</a> · <a href="#top">Back to top</a></span></div>
</footer>
'''

MBAR = '''<nav class="mbar" aria-label="Contact"><a href="https://wa.me/8613308195790">WhatsApp</a><a href="mailto:tommy@erdimail.com">Email</a><a class="q" href="https://erdilrf.com/contact/">Get a quote</a></nav>
'''


import re, math, html as H



def _txt(s):
    return H.unescape(re.sub(r'<[^>]+>', ' ', s)).strip()


def _meters(s):
    s = _txt(s).replace(',', '')
    m = re.match(r'([\d.]+)\s*(km|m)\b', s)
    if not m:
        return None
    v = float(m.group(1))
    return v * 1000 if m.group(2) == 'km' else v


def rows_from_tables(doc):
    """(range_m, is_erdi) for every row of every module table on the page."""
    out, seen = [], set()
    for t in re.findall(r'<table class="cards"[^>]*>(.*?)</table>', doc, re.S):
        head = re.search(r'<thead>(.*?)</thead>', t, re.S)
        if not head:
            continue
        ths = [_txt(x) for x in re.findall(r'<th[^>]*>(.*?)</th>', head.group(1), re.S)]
        if 'Max range' not in ths or 'Model' not in ths:
            continue
        ir, im, ib = ths.index('Max range'), ths.index('Model'), ths.index('Brand') if 'Brand' in ths else 0
        for attrs, tr in re.findall(r'<tr([^>]*)>(.*?)</tr>', t, re.S):
            tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
            if len(tds) <= max(ir, im):
                continue
            key = (_txt(tds[ib]), _txt(tds[im]))
            r = _meters(tds[ir])
            if r and key not in seen:
                seen.add(key)
                out.append((r, 'erdi' in attrs))
    return out


def rows_from_dataset(rows):
    return [(float(r['max_range_m']), str(r.get('brand', '')).upper().startswith('ERDI')) for r in rows if r.get('max_range_m')]


def range_plot(pts, label, compact=False):
    """Log-scale strip plot of max published range, 0.1 m .. 100 km. Dots keep their true x and only stack
    vertically inside a narrow bin; nothing is clipped. Static SVG."""
    if not pts:
        return ''
    W, L, R = 640, 8, 8
    lo, hi = math.log10(0.1), math.log10(100000)
    X = lambda v: L + (math.log10(v) - lo) / (hi - lo) * (W - L - R)
    pts = [p for p in pts if 0.1 <= p[0] <= 100000]
    r, step = (2.3, 5.0) if compact else (3.4, 7.6)
    cols = {}
    stacks = []
    for v, erdi in sorted(pts, key=lambda p: (not p[1], p[0])):
        k = round(X(v) / (2 * r + 0.8))
        n = cols.get(k, 0); cols[k] = n + 1
        stacks.append((X(v), n, erdi))
    top = max(n for _, n, _ in stacks) + 1
    base = 10 + top * step
    Ht = base + 30
    dots = [f'<circle cx="{x:.1f}" cy="{base - r - 1.5 - n * step:.1f}" r="{r}" class="{"d-e" if e else "d-o"}"/>' for x, n, e in stacks]
    ticks = ''.join(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{base}" y2="{base + 5}" class="tk"/><text x="{X(v):.1f}" y="{base + 20}" class="tl">{t}</text>'
                    for v, t in ((0.1, '0.1 m'), (1, '1 m'), (10, '10 m'), (100, '100 m'), (1000, '1 km'), (10000, '10 km'), (100000, '100 km')))
    n_e = sum(1 for p in pts if p[1])
    return (f'<figure class="rplot"><figcaption><span>{label}</span>'
            f'<span class="rp-key"><i class="k-e"></i>ERDI {n_e}<i class="k-o"></i>other makers {len(pts) - n_e}</span></figcaption>'
            f'<svg viewBox="0 0 {W} {Ht:.0f}" role="img" aria-label="Maximum published range of {len(pts)} rows, log scale from 0.1 m to 100 km">'
            f'<line x1="{L}" x2="{W - R}" y1="{base}" y2="{base}" class="ax"/>{ticks}{"".join(dots)}</svg>'
            + ('' if compact else '<p class="rp-note">Snapshot of the whole database. One dot per row at its maximum published range, log scale. Makers quote range under their own target condition, so compare the condition column too.</p>')
            + '</figure>')


def strip_head(doc):
    head, body = doc.split('</head>', 1)
    head = re.sub(r'<style>.*?</style>\s*', '', head, flags=re.S)
    head = re.sub(r'<link rel="preload" as="(image|font)"[^>]*>\s*', '', head)
    head = re.sub(r'<meta name="theme-color" content="[^"]*">', '<meta name="theme-color" content="#2345D8">', head)
    head = re.sub(r"<script>document\.documentElement\.classList\.add\('js'\);.*?</script>\s*", '', head, flags=re.S)
    return head, body


def lead_paragraphs(body):
    """The <p> run right after the section nav at the top of main."""
    m = re.search(r'(<main id="main"[^>]*><div class="wrap prose">\s*<nav>.*?</nav>\s*)((?:<p\b[^>]*>.*?</p>\s*)+)', body, re.S)
    if not m:
        return None, []
    ps = re.findall(r'<p\b[^>]*>.*?</p>', m.group(2), re.S)
    return m, ps


def restyle(doc, css, kind, dataset_rows=None, current='', js=''):
    if 'data-c-split' in doc:
        return doc
    head, body = strip_head(doc)
    m = re.search(r'<link rel="canonical"[^>]*>', head)
    ins = FONTS + f'<style>{css}</style>\n'
    head = head.replace(m.group(0), m.group(0) + '\n' + ins, 1) if m else head + ins

    body = re.sub(r'<div class="scroll-line"[^>]*></div>\s*', '', body)
    body = re.sub(r'<header class="nav.*?</header>\s*<div class="mpanel".*?</ul>\s*</div>\s*', header(current), body, count=1, flags=re.S)

    hm = re.search(r'<section class="phero.*?</section>\s*', body, re.S)
    if hm:
        sec = hm.group(0)
        crumbs = re.search(r'<p class="crumbs">.*?</p>', sec, re.S)
        h1 = re.sub(r' class="vt-[a-z]+"', '', re.search(r'<h1[^>]*>.*?</h1>', sec, re.S).group(0))
        h1 = h1.replace('1535 / 1550 nm', '1535' + chr(160) + '/' + chr(160) + '1550' + chr(160) + 'nm')
        lede = re.search(r'<p class="ph-lede">.*?</p>', sec, re.S)
        meta = re.search(r'<div class="ph-meta">(.*?)</div>', sec, re.S)
        cls = 'sh sh-page'
        if kind == 'decoder':
            # the real input moves into the white half: Paste / Serial share one protocol selector
            g = re.search(r'<div class="grid">\s*<section class="card">(.*?)</section>\s*<section class="card">(.*?)</section>\s*</div>\s*', body, re.S)
            right = ''
            if g:
                paste, serial = g.group(1), g.group(2)
                proto = re.search(r'<label for="profile">.*?<div class="muted" id="srcnote"></div>', serial, re.S).group(0)
                serial_rest = serial.replace(proto, '', 1)
                baud = re.search(r'<label for="baud">.*?<select id="baud"></select>\s*', proto, re.S)
                if baud:
                    proto = proto.replace(baud.group(0), '', 1)
                    serial_rest = baud.group(0) + serial_rest
                right = ('<div class="io">'
                         '<div class="io-tabs" role="group" aria-label="Input"><button type="button" class="io-t" data-io="paste" aria-pressed="true">Paste</button>'
                         '<button type="button" class="io-t" data-io="serial" aria-pressed="false">Serial</button></div>'
                         f'<div class="io-proto">{proto}</div>'
                         f'<div class="io-pane" data-pane="paste">{paste.strip()}</div>'
                         f'<div class="io-pane" data-pane="serial">{serial_rest.strip()}</div></div>')
                body = body.replace(g.group(0), '', 1)
            left = (f'{crumbs.group(0) if crumbs else ""}{h1}{lede.group(0) if lede else ""}'
                    f'<div class="sh-cta">{meta.group(1) if meta else ""}</div>')
            cls += ' sh-dec'
        else:
            has_tbl = 'class="tbl"' in body
            lm, ps = lead_paragraphs(body)
            rule = ''
            if lm and ps:
                if kind == 'db-index':
                    take, rest = ps[1:2], ps[:1] + ps[2:]
                else:
                    take, rest = ps, []
                rule = ''.join(take)
                new_run = ''
                if rest:
                    new_run = '<details class="method"><summary>About this dataset, scope and guides</summary>' + ''.join(rest) + '</details>\n'
                body = body.replace(lm.group(0), lm.group(1) + new_run, 1)
            date = re.search(r'data date (\d{4}-\d{2}-\d{2})', body)
            dl = (f'<p class="sh-dl"><span class="d">Data date {date.group(1) if date else ""}</span>'
                  '<a href="https://erditech.com/laser-rangefinder-module-database/data/modules.csv">CSV</a>'
                  '<a href="https://erditech.com/laser-rangefinder-module-database/data/modules.json">JSON</a>'
                  '<a href="https://github.com/ErdiTech/laser-rangefinder-module-database">GitHub</a></p>')
            right = f'<div class="sh-rule">{rule}{dl}</div>'
            if kind == 'db-index':
                # hero shows the dataset's own counts; the full paragraph moves into the About disclosure
                tx = re.sub(r'<[^>]+>', '', rule)
                mm = re.search(r'Compare (\d+) single-point.*?plus (\d+) single-beam scanning rangefinders and (\d+) pulsed laser sources; (\d+) rows\) from\s+(\d+) manufacturers', tx, re.S)
                if mm:
                    n_mod, n_scan, n_src, n_rows, n_mk = mm.groups()
                    cards = (f'<ul class="ds-cards"><li><b>{n_rows}</b><span>rows</span></li><li><b>{n_mod}</b><span>single-point modules</span></li>'
                             f'<li><b>{n_scan}</b><span>scanning rangefinders</span></li><li><b>{n_src}</b><span>laser sources</span></li>'
                             f'<li><b>{n_mk}</b><span>manufacturers</span></li></ul>')
                    pts0 = rows_from_tables(body)
                    mini = range_plot(pts0, f'Max published range · {len(pts0)} of {n_rows} rows', compact=True)
                    right = f'<div class="sh-rule">{cards}{mini}<p class="muted">Every value is copied from the manufacturer&#39;s own product page or datasheet, with the source link and the date it was read.</p>{dl}</div>'
                    body = body.replace('<details class="method"><summary>About this dataset, scope and guides</summary>',
                                        '<details class="method"><summary>About this dataset, scope and guides</summary>' + rule, 1)
            target = '#f' if kind == 'db-index' else ('#table' if has_tbl else '#main')
            jump = 'See the table' if has_tbl else 'See the list'
            plain_h1 = re.sub(r'<[^>]+>', '', h1)
            if len(plain_h1) > 44:
                cls += ' sh-long'
            left = (f'{crumbs.group(0) if crumbs else ""}{h1}{lede.group(0) if lede else ""}'
                    f'{"<div class=" + chr(34) + "sh-meta" + chr(34) + ">" + meta.group(1) + "</div>" if meta else ""}'
                    f'<div class="sh-cta"><a class="on-link" href="{target}">{jump} ↓</a></div>')
        hero = (f'<section class="{cls}" data-c-split>\n<div class="sh-l"><div class="sh-in">{left}</div></div>\n'
                f'<div class="sh-r">{right}</div>\n</section>\n')
        body = body.replace(sec, hero, 1)

    # first module table gets an anchor for the hero jump link; driver identifiers break at underscores
    body = body.replace('<div class="tbl">', '<div class="tbl" id="table">', 1)
    for _ in range(3):
        body = re.sub(r'(>[^<]*?)AP_RangeFinder', lambda mm: mm.group(1) + 'AP_<wbr>RangeFinder', body)
    # decoder: a new batch clears the previous reading, so an all-bad batch never shows the last good distance
    body = body.replace('$("rows").textContent = ""; count = 0; log = [];\n  dec = new Decoder(sel.value);',
                        '$("rows").textContent = ""; count = 0; log = []; $("big").textContent = "-";\n  dec = new Decoder(sel.value);', 1)
    # range filter labels say what they filter (the published maximum range), ids and logic unchanged
    body = body.replace('<label>Min range (m)<input id="rmin"', '<label>Max range from (m)<input id="rmin"', 1)
    body = body.replace('<label>Max range up to (m)<input id="rmax"', '<label>Max range to (m)<input id="rmax"', 1)
    # wide module tables get the fixed 13/14 column grid
    def widen(mt):
        n = len(re.findall(r'<th\b', re.search(r'<thead>.*?</thead>', mt.group(0), re.S).group(0))) if '<thead>' in mt.group(0) else 0
        if n >= 13:
            return mt.group(0).replace('<table class="cards"', f'<table class="cards wide{" w14" if n >= 14 else ""}"', 1)
        return mt.group(0)
    body = re.sub(r'<table class="cards"[^>]*>.*?</thead>', widen, body, flags=re.S)
    body = re.sub(r'<div class="tbl"( id="table")?>', lambda mm: f'<div class="tbl"{mm.group(1) or ""} tabindex="0" role="region" aria-label="Module table, scrolls sideways">', body)

    body = re.sub(r'<section class="cine-beat".*?</section>\s*', '', body, flags=re.S)
    body = re.sub(r'<footer class="site">.*?</footer>\s*', FOOTER, body, count=1, flags=re.S)
    body = re.sub(r'<nav class="mbar".*?</nav>\s*', lambda _m: MBAR, body, count=1, flags=re.S)
    body = re.sub(r'<a class="float-cta.*?</a>\s*', '', body, flags=re.S)
    body = re.sub(r'<button class="to-top".*?</button>\s*', '', body, flags=re.S)
    body = re.sub(r'<div class="curtain"[^>]*></div>\s*', '', body)
    body = re.sub(r'<script src="/assets/js/lenis[^"]*" defer></script>\s*', '', body)
    body = re.sub(r'<script src="/assets/js/motion\.[^"]*" defer></script>\s*', '', body)
    body = re.sub(r'<script type="module">\s*// inner pages: the same live USGS.*?</script>\s*', '', body, flags=re.S)
    body = re.sub(r'<script type="module">\s*//[^\n]*point cloud.*?</script>\s*', '', body, flags=re.S)
    body = body.replace(' data-magnetic', '').replace(' data-cursor="Quote"', '')
    if js:
        body = body.replace('</body>', f'<script>{js}</script>\n</body>', 1)
    return head + '</head>' + body

CSS = '@font-face{font-family:"Geist";src:url("/assets/fonts/erdi-sans.woff2") format("woff2");font-weight:400 600;font-style:normal;font-display:swap}@font-face{font-family:"Geist Mono";src:url("/assets/fonts/erdi-mono.woff2") format("woff2");font-weight:400 500;font-style:normal;font-display:swap}:root{--cobalt:#2345D8;--cobalt-hover:#1937B6;--cobalt-pressed:#152D94;--on-cobalt:#FFFFFF;--on-cobalt-muted:#E2E9FF;--paper:#FFFFFF;--ink:#111820;--muted:#526174;--rule:#D7DFE8;--control-line:#7A879A;--rule-blue:#7388ED;--table-head:#EEF2F6;--stripe:#F7F9FB;--row-hover:#EEF3FF;--erdi-row:#EAF0FF;--erdi-hover:#DDE7FF;--erdi-mark:#2345D8;--link:#2345D8;--link-hover:#152D94;--ok:#097249;--ok-bg:#ECF8F1;--error:#A22F24;--error-bg:#FFF2ED;--sans:"Geist",system-ui,-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;--mono:"Geist Mono",ui-monospace,"SFMono-Regular",Menlo,Consolas,monospace;--r:4px;--m:72px;--seam:calc(100% * 5 / 12);--ease:cubic-bezier(.2,.7,.2,1)}*,*::before,*::after{box-sizing:border-box}html{-webkit-text-size-adjust:100%;text-size-adjust:100%}body{margin:0;background:var(--paper);color:var(--ink);font:400 16px/25px var(--sans);-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums}img,svg{display:block;max-width:100%;height:auto}a{color:var(--link);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}a:hover{color:var(--link-hover)}:focus-visible{outline:3px solid var(--cobalt);outline-offset:2px}.mono,code{font-family:var(--mono);font-variant-ligatures:none}code{font-size:.92em}h1,h2,h3{margin:0;font-weight:600;color:inherit}h2{font-size:40px;line-height:44px;letter-spacing:-.025em}h3{font-size:26px;line-height:32px;letter-spacing:-.02em}p{margin:0 0 16px}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.skip{position:absolute;left:-9999px;top:8px;z-index:100;background:var(--ink);color:#fff;padding:10px 14px}.skip:focus{left:8px}.sprite{display:none}.muted{color:var(--muted)}.kick{font:500 12px/16px var(--mono);letter-spacing:.05em;text-transform:uppercase;color:var(--muted);margin:0 0 16px}.kick-on{font:500 12px/16px var(--mono);letter-spacing:.05em;text-transform:uppercase;color:var(--on-cobalt-muted);margin:0 0 16px}.kick-on span{margin:0 6px}.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 18px;border-radius:4px;font:600 16px/1 var(--sans);text-decoration:none;border:1px solid transparent;white-space:nowrap;transition:background-color .12s var(--ease),color .12s var(--ease),border-color .12s var(--ease)}.btn-white,.sh-l .btn-red{background:#fff;color:var(--cobalt)}.btn-white:hover,.sh-l .btn-red:hover{background:var(--on-cobalt-muted);color:var(--cobalt-pressed)}.btn-blue{background:var(--cobalt);color:#fff}.btn-blue:hover{background:var(--cobalt-hover);color:#fff}.btn-blue:active{background:var(--cobalt-pressed)}.btn-line,.sh-l .btn-ghost{background:transparent;color:#fff;border-color:currentColor}.btn-line:hover,.sh-l .btn-ghost:hover{color:#fff;background:var(--cobalt-hover)}.btn-ink,.btn-red{background:var(--ink);color:#fff}.btn-ink:hover,.btn-red:hover{background:#000;color:#fff}.btn-ghost{background:transparent;color:var(--ink);border-color:currentColor}.btn-sm{min-height:40px;padding:0 14px;font-size:15px}.tlink{font-weight:600;text-decoration:none;display:inline-flex;align-items:center;gap:6px;min-height:44px}.tlink::after{content:"→"}.tlink:hover{text-decoration:underline}.on-link{color:#fff;font-weight:600;text-decoration-color:rgba(255,255,255,.6)}.on-link:hover{color:#fff;text-decoration-color:#fff}.sh-l :focus-visible,.sb-l :focus-visible{outline-color:#fff}.hd{position:absolute;inset:0 0 auto 0;z-index:20;height:64px;display:grid;grid-template-columns:var(--seam) 1fr auto;align-items:center}.hd-brand{grid-column:1;display:flex;align-items:center;gap:14px;padding-left:var(--m);text-decoration:none;color:#fff;min-height:44px;justify-self:start}.hd-brand img{width:132px;filter:brightness(0) invert(1)}.hd-brand span{font:500 12px/16px var(--mono);letter-spacing:.05em;color:var(--on-cobalt-muted);padding-left:14px;border-left:1px solid var(--rule-blue)}.hd-brand:focus-visible{outline-color:#fff}.hd-nav{grid-column:2;padding-left:40px}.hd-nav ul{display:flex;gap:2px;list-style:none;margin:0;padding:0}.hd-nav a{display:flex;align-items:center;min-height:44px;padding:0 12px;color:var(--ink);text-decoration:none;font:500 15px/1 var(--sans);border-radius:4px}.hd-nav a:hover{background:var(--stripe);color:var(--ink)}.hd-nav a[aria-current]{box-shadow:inset 0 -2px 0 var(--cobalt)}.hd-cta{grid-column:3;margin-right:var(--m);min-height:40px;padding:0 16px;font-size:15px}.hd-menu{display:none}.sh{display:grid;grid-template-columns:var(--seam) 1fr;position:relative}.sh-l{background:var(--cobalt);color:var(--on-cobalt);padding:128px var(--m) 56px;display:flex;flex-direction:column;justify-content:center}.sh-l h1{font-size:56px;line-height:58px;letter-spacing:-.03em;text-wrap:balance}.sh-l p,.sh-l .ph-lede{color:var(--on-cobalt-muted)}.sh-l strong{color:#fff;font-weight:600}.sh-l a:not(.btn){color:#fff;text-decoration-color:rgba(255,255,255,.6)}.sh-in{max-width:520px}.sh-r{background:#fff;padding:128px var(--m) 56px 48px;display:flex;flex-direction:column;justify-content:center;min-width:0}.crumbs{font:500 12px/17px var(--mono);letter-spacing:.05em;text-transform:uppercase;color:var(--on-cobalt-muted);margin:0 0 20px;display:flex;flex-wrap:wrap;gap:6px 8px}.crumbs a{color:var(--on-cobalt-muted)!important;text-decoration:none}.crumbs a:hover{color:#fff!important;text-decoration:underline}.ph-lede{font-size:17px;line-height:26px;margin:20px 0 0}.sh-meta{display:flex;flex-wrap:wrap;gap:4px 20px;margin:20px 0 0;font:400 12px/17px var(--mono);color:var(--on-cobalt-muted)}.sh-cta{display:flex;flex-wrap:wrap;gap:12px 20px;margin-top:28px;align-items:center}.sh-cta>span{font:400 14px/1.4 var(--mono);color:var(--on-cobalt-muted)}.sh-cta>a:not(.btn){font-weight:600}.sh-rule{max-width:64ch;font-size:16px;line-height:25px;color:var(--ink)}.sh-rule p{margin:0 0 12px}.sh-rule .muted{font-size:14px;line-height:21px}.sh-dl{display:flex;flex-wrap:wrap;gap:4px 16px;margin:4px 0 0;font:500 13px/20px var(--mono)}.sh-dl a{font-weight:500}.sh-dl .d{color:var(--muted)}.rplot{margin:20px 0 0;max-width:640px}.rplot figcaption{display:flex;flex-wrap:wrap;justify-content:space-between;gap:4px 20px;align-items:baseline;border-bottom:1px solid var(--ink);padding-bottom:8px;margin-bottom:4px;font:500 12px/16px var(--mono)}.rp-key{color:var(--muted);display:flex;gap:6px;align-items:center}.rp-key i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-left:8px}.k-e{background:var(--cobalt)}.k-o{border:1.5px solid var(--ink)}.rplot svg{width:100%;height:auto;overflow:visible}.rplot .ax,.rplot .tk{stroke:var(--ink);stroke-width:1}.rplot .tl{font:400 12px var(--mono);fill:var(--muted);text-anchor:middle}.rplot .d-e{fill:var(--cobalt)}.rplot .d-o{fill:#fff;stroke:var(--ink);stroke-width:1.2}.rp-note{font-size:13px;line-height:19px;color:var(--muted);margin:6px 0 0}.page-body{padding:48px 0 80px}.page-body>.wrap{padding:0 48px;max-width:1600px;margin:0 auto}.prose>p,.prose>ul,.prose>ol,.prose>h2,.prose>h3,.prose>.muted,.prose>details{max-width:760px;margin-left:24px}.prose>nav:first-child{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 40px 24px;font-size:0}.prose>nav:first-child a{font:500 14px/1 var(--sans);color:var(--ink);text-decoration:none;border:1px solid var(--control-line);border-radius:4px;padding:0 14px;min-height:40px;display:inline-flex;align-items:center}.prose>nav:first-child a:hover{background:var(--stripe)}.prose>nav:first-child a[aria-current]{background:var(--ink);color:#fff;border-color:var(--ink)}.prose h2{font-size:26px;line-height:32px;margin-top:48px;margin-bottom:12px}.prose ul,.prose ol{padding-left:0;list-style:none;counter-reset:w}.prose>ul>li{counter-increment:w;position:relative;padding:10px 0 10px 44px;border-top:1px solid var(--rule)}.prose>ul>li:last-child{border-bottom:1px solid var(--rule)}.prose>ul>li::before{content:counter(w,decimal-leading-zero);position:absolute;left:0;top:11px;font:500 13px/24px var(--mono);color:var(--cobalt)}.gen-note{font-size:13px;line-height:20px;color:var(--muted);margin:16px 0 0 24px!important;max-width:1000px!important}details.method{margin-top:16px}details.method summary,.dim summary{cursor:pointer;font-weight:600;color:var(--link);min-height:44px;display:inline-flex;align-items:center;gap:8px;list-style:none}details.method summary::-webkit-details-marker,.dim summary::-webkit-details-marker{display:none}details.method summary::before,.dim summary::before{content:"›";display:inline-block;font-size:18px;transition:transform .14s var(--ease)}details.method[open] summary::before,.dim[open] summary::before{transform:rotate(90deg)}.f{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:12px 16px;align-items:end;margin:0 0 16px;padding:20px 24px;border:1px solid var(--rule);background:#fff}.f label{display:flex;flex-direction:column;gap:6px;font:500 12px/16px var(--sans);color:var(--ink);min-width:0;grid-column:span 2}.f>label:first-child{grid-column:span 4}.f>label:nth-of-type(n+6){grid-column:span 3}.f input,.f select{font:400 15px/20px var(--sans);color:var(--ink);background:#fff;border:1px solid var(--control-line);border-radius:4px;height:44px;padding:0 12px;width:100%;min-width:0}.f input:focus,.f select:focus{outline:3px solid var(--cobalt);outline-offset:0;border-color:var(--cobalt)}.f #cnt{grid-column:span 2;font:500 15px/44px var(--mono);color:var(--ink)}.f .clr{grid-column:span 1;justify-self:end;font:500 14px/44px var(--sans);color:var(--link);background:none;border:0;cursor:pointer;padding:0;text-decoration:underline;text-underline-offset:3px;white-space:nowrap}.f .ftg{display:none}details.dist{margin:0 0 16px 24px}details.dist summary{cursor:pointer;font-weight:600;color:var(--link);min-height:44px;display:inline-flex;align-items:center;gap:8px;list-style:none}details.dist summary::-webkit-details-marker{display:none}details.dist summary::before{content:"›";font-size:18px;transition:transform .14s var(--ease)}details.dist[open] summary::before{transform:rotate(90deg)}details.dist .rplot{max-width:760px;margin:8px 0 8px}.tbl,.tablewrap,.prose div.wrap{overflow:auto;border:1px solid var(--rule);background:#fff;margin:16px 0 0;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}.tbl{max-height:min(68svh,720px)}.prose div.wrap{margin:12px 0 24px 24px;width:max-content;max-width:calc(100% - 24px)}table{border-collapse:separate;border-spacing:0;width:100%;font-size:14px;line-height:20px}thead th{position:sticky;top:0;z-index:2;background:var(--table-head);color:var(--ink);font:600 12px/16px var(--sans);text-align:left;vertical-align:bottom;padding:14px 8px 12px;border-bottom:1px solid var(--control-line);white-space:normal}.prose div.wrap thead th{position:static}td{padding:10px 8px;border-bottom:1px solid var(--rule);vertical-align:top;background:#fff;overflow-wrap:anywhere}tbody tr:nth-child(even) td{background:var(--stripe)}tbody tr:hover td{background:var(--row-hover)}tbody tr:last-child td{border-bottom:0}td.n,th.n{text-align:right}table.cards td:empty::after{content:"–";color:var(--muted)}td:first-child{overflow-wrap:normal;word-break:normal}td.n{font:500 14px/20px var(--mono);white-space:nowrap;overflow-wrap:normal}tr.erdi td{background:var(--erdi-row)!important}tr.erdi:hover td{background:var(--erdi-hover)!important}tr.erdi td:first-child{box-shadow:inset 3px 0 0 var(--erdi-mark);font-weight:600}tr.self td{font-weight:600;border-top:1px solid var(--ink);border-bottom:1px solid var(--ink)}table.cards td:nth-child(2) a{font-weight:600}table.wide{table-layout:fixed;min-width:1280px}table.wide th:nth-child(1){width:92px}table.wide th:nth-child(2){width:128px}table.wide th:nth-child(3){width:58px}table.wide th:nth-child(4){width:98px}table.wide th:nth-child(5){width:202px}table.wide th:nth-child(6){width:76px}table.wide th:nth-child(7){width:112px}table.wide th:nth-child(8){width:110px}table.wide th:nth-child(9){width:108px}table.wide th:nth-child(10){width:66px}table.wide th:nth-child(11){width:74px}table.wide th:nth-child(12){width:116px}table.wide th:nth-child(13){width:104px}table.wide.w14{min-width:1488px}table.wide th:nth-child(14){width:208px}table.wide th:nth-child(3),table.wide th:nth-child(4),table.wide th:nth-child(6),table.wide th:nth-child(10),table.wide th:nth-child(11){text-align:right}td:last-child a{display:inline-block}.q-btn{display:inline-flex!important;align-items:center;min-height:30px;margin:4px 0 0;padding:0 10px;border:1px solid var(--cobalt);border-radius:4px;color:var(--cobalt);text-decoration:none;font:600 13px/1 var(--sans);background:#fff}.q-btn:hover{background:var(--cobalt);color:#fff}details.more{display:inline}details.more summary{display:inline;cursor:pointer;color:var(--link);font-weight:500;text-decoration:underline;text-underline-offset:3px;list-style:none}details.more summary::-webkit-details-marker{display:none}details.more[open] summary{display:none}#t thead th{cursor:pointer;user-select:none;padding-right:20px}#t thead th::after{content:"↕";position:absolute;right:6px;bottom:12px;font-size:11px;color:var(--muted)}#t thead th[aria-sort=ascending]::after{content:"↑";color:var(--cobalt)}#t thead th[aria-sort=descending]::after{content:"↓";color:var(--cobalt)}#t thead th:hover{background:#E3E9F0}.tview{display:none}.cta-band{display:grid;grid-template-columns:var(--seam) 1fr;margin:0}.cta-band>.wrap{display:contents}.cta-band>.wrap>div:first-child{background:var(--cobalt);color:#fff;padding:72px var(--m)}.cta-band>.wrap>div:last-child{background:#fff;padding:72px var(--m) 72px 48px;display:flex;flex-direction:column;justify-content:center;border-top:1px solid var(--rule)}.cta-band .kick{color:var(--on-cobalt-muted)}.cta-band h2 em{font-style:normal}.cta-band .facts{list-style:none;padding:0;margin:32px 0 0;display:grid;grid-template-columns:1fr 1fr;gap:20px 24px;max-width:420px}.cta-band .facts b{display:block;font:500 26px/1 var(--mono);color:#fff}.cta-band .facts span{display:block;font-size:13px;line-height:18px;color:var(--on-cobalt-muted);margin-top:6px}.cta-band p{max-width:56ch}.cta-band .acts{display:flex;flex-wrap:wrap;gap:12px}.cta-band .btn-red{background:var(--cobalt)}.cta-band .btn-red:hover{background:var(--cobalt-hover)}.cta-band .ic{display:none}.cta-direct{display:flex;flex-wrap:wrap;gap:8px 24px;margin-top:20px;font-size:14px}.ft{border-top:1px solid var(--ink);background:#fff;font-size:14px;line-height:21px;color:var(--muted)}.ft-top{display:grid;grid-template-columns:var(--seam) 1fr}.ft-l{padding:48px var(--m)}.ft-r{padding:48px var(--m) 48px 48px;border-left:1px solid var(--rule)}.ft-mark{font:600 26px/32px var(--sans);letter-spacing:-.02em;color:var(--ink);margin:0 0 12px}.ft-direct{display:flex;flex-direction:column;gap:2px;margin-top:16px;font-size:13px}.ft-direct a{min-height:32px;display:inline-flex;align-items:center}.ft-cols{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:24px}.ft-cols li{display:flex;flex-direction:column}.ft-cols a{color:var(--ink);text-decoration:none;min-height:36px;display:flex;align-items:center}.ft-cols a:hover{text-decoration:underline;color:var(--link)}.ft-h{font:500 12px/16px var(--mono);letter-spacing:.05em;text-transform:uppercase;margin-bottom:8px}.ft-legal{display:flex;flex-wrap:wrap;gap:8px 32px;justify-content:space-between;padding:16px var(--m);border-top:1px solid var(--rule);font-size:13px}.mbar{display:none}.hd-q{display:none}@media (prefers-reduced-motion:reduce){*,*::before,*::after{transition:none!important;animation:none!important;scroll-behavior:auto!important}}@media (max-width:1023px){:root{--m:32px}.hd{position:static;background:var(--cobalt);grid-template-columns:auto 1fr auto;height:64px}.hd-nav{padding-left:16px}.hd-nav a{color:#fff;padding:0 8px;font-size:14px}.hd-nav a:hover{background:var(--cobalt-hover);color:#fff}.hd-cta{background:#fff;color:var(--ink)}.sh,.cta-band,.ft-top{grid-template-columns:1fr}.sh-l{padding:40px var(--m) 40px}.sh-r{padding:32px var(--m) 40px}.ft-r{border-left:0;border-top:1px solid var(--rule);padding:32px var(--m)}.cta-band>.wrap>div:last-child{padding:48px var(--m)}.f label,.f>label:nth-of-type(n+6){grid-column:span 4}.f>label:first-child{grid-column:span 12}.f #cnt{grid-column:span 8}.f .clr{grid-column:span 4}.page-body>.wrap{padding:0 var(--m)}}@media (max-width:860px){.hd-nav{display:none}.hd-menu{display:block}}@media (max-width:767px){:root{--m:20px}body{font-size:16px;line-height:24px}h2{font-size:30px;line-height:34px}h3{font-size:22px;line-height:27px}.hd{height:56px;display:flex;justify-content:space-between;padding-right:8px;position:relative;z-index:30}.hd-brand{padding-left:20px}.hd-brand img{width:116px}.hd-brand span{display:none}.hd-cta{display:none}.hd-q{display:inline-flex;align-items:center;min-height:36px;padding:0 12px;margin-left:auto;margin-right:4px;border-radius:4px;background:#fff;color:var(--cobalt);font:600 14px/1 var(--sans);text-decoration:none}body{padding-bottom:64px}.mbar{display:grid;grid-template-columns:1fr 1fr 1.3fr;gap:8px;position:fixed;left:0;right:0;bottom:0;z-index:40;background:#fff;border-top:1px solid var(--rule);padding:8px 12px calc(8px + env(safe-area-inset-bottom))}.mbar a{display:flex;align-items:center;justify-content:center;min-height:44px;border-radius:4px;font:600 14px/1 var(--sans);text-decoration:none;color:var(--ink);border:1px solid var(--control-line)}.mbar a.q{background:var(--cobalt);color:#fff;border-color:var(--cobalt)}.hd-menu summary{list-style:none;display:flex;align-items:center;gap:10px;min-height:44px;padding:0 12px;color:#fff;font:500 15px/1 var(--sans);cursor:pointer;border-radius:4px}.hd-menu summary::-webkit-details-marker{display:none}.hd-menu summary span{position:relative;display:block;width:18px;height:1.5px;background:#fff}.hd-menu summary span::before,.hd-menu summary span::after{content:"";position:absolute;left:0;width:18px;height:1.5px;background:#fff;top:-6px}.hd-menu summary span::after{top:6px}.hd-menu[open] summary span{background:transparent}.hd-menu[open] summary span::before{top:0;transform:rotate(45deg)}.hd-menu[open] summary span::after{top:0;transform:rotate(-45deg)}.hd-menu summary:focus-visible{outline-color:#fff}.hd-menu ul{position:absolute;left:0;right:0;top:56px;background:#fff;list-style:none;margin:0;padding:4px 20px 20px;border-bottom:1px solid var(--ink)}.hd-menu li a:not(.btn){display:flex;min-height:48px;align-items:center;color:var(--ink);text-decoration:none;font-size:17px;border-bottom:1px solid var(--rule)}.hd-menu li .btn{width:100%;margin-top:16px}.sh-l{padding:28px 20px 32px}.sh-r{padding:24px 20px 28px}.sh-l h1{font-size:34px;line-height:37px;letter-spacing:-1px}.crumbs{margin-bottom:14px}.ph-lede{font-size:16px;line-height:24px}.sh-cta{margin-top:24px}.page-body{padding:28px 0 56px}.page-body>.wrap{padding:0 16px}.prose>p,.prose>ul,.prose>ol,.prose>h2,.prose>h3,.prose>.muted,.prose>details,.gen-note{margin-left:4px!important}.prose>nav:first-child{flex-wrap:nowrap;overflow-x:auto;margin:0 -16px 28px;padding:0 20px 4px;scrollbar-width:none}.prose>nav:first-child a{flex:none}.prose h2{font-size:22px;line-height:27px;margin-top:36px}.prose div.wrap{margin-left:0;max-width:100%}.f{grid-template-columns:1fr 1fr;gap:12px;padding:16px;margin:0 0 12px}.f label,.f>label:nth-of-type(n+6){grid-column:span 1}.f>label:first-child{grid-column:1/-1}.f>label:nth-of-type(n+6){grid-column:1/-1}.f input,.f select{height:48px;font-size:16px}.f .ftg{display:flex;align-items:center;min-height:44px;font:600 15px/1 var(--sans);color:var(--link);background:none;border:0;padding:0;cursor:pointer;grid-column:1}.f #cnt{grid-column:2;text-align:right}.f .clr{grid-column:1/-1;justify-self:start}.f.folded>label:not(:first-child){display:none}details.dist{margin-left:4px}.tbl{max-height:min(62svh,560px)}.tview{display:flex;margin:20px 0 0;border:1px solid var(--control-line);border-radius:4px;width:max-content;overflow:hidden}.tview button{font:600 14px/1 var(--sans);min-height:44px;padding:0 14px;border:0;background:#fff;color:var(--ink);cursor:pointer}.tview button[aria-pressed=true]{background:var(--ink);color:#fff}.tview+.tbl{margin-top:8px}.tsum table.wide{min-width:0;table-layout:fixed;width:100%}.tsum .x{display:none}.tsum table.wide th:nth-child(1){width:22%}.tsum table.wide th:nth-child(2){width:33%}.tsum table.wide th:nth-child(3){width:16%}.tsum table.wide th:nth-child(4){width:29%}.tbl:not(.tsum) table.wide td:nth-child(2),.tbl:not(.tsum) table.wide th:nth-child(2){position:sticky;left:0;z-index:1;box-shadow:1px 0 0 var(--rule)}.tbl:not(.tsum) table.wide th:nth-child(2){z-index:3}.cta-band>.wrap>div:first-child,.cta-band>.wrap>div:last-child{padding:40px 20px}.ft-l{padding:40px 20px 24px}.ft-r{padding:24px 20px}.ft-cols{grid-template-columns:1fr 1fr}.ft-legal{flex-direction:column;padding:16px 20px 24px}}.sh-long .sh-l h1{font-size:48px;line-height:51px}@media (max-width:767px){.sh-long .sh-l h1{font-size:30px;line-height:34px}}.sh-meta{font-size:13px;line-height:19px}@media (max-width:767px){.mbar{transition:transform .2s var(--ease)}.mbar.hide{transform:translateY(110%)}}.hf-id b a{color:var(--ink);text-decoration:none}.hf-id b a:hover{color:var(--link)}.ds-cards{list-style:none;margin:0 0 16px;padding:0;display:grid;grid-template-columns:repeat(5,auto);justify-content:start;gap:8px 32px;border-top:1px solid var(--ink);padding-top:14px}.ds-cards b{display:block;font:500 32px/36px var(--sans);letter-spacing:-.02em;color:var(--ink)}.ds-cards span{display:block;font-size:13px;line-height:17px;color:var(--muted);max-width:11ch}table.wide th:nth-child(12){width:136px}@media (max-width:767px){.ds-cards{grid-template-columns:repeat(3,auto);gap:10px 24px}.ds-cards b{font-size:24px;line-height:28px}.hf-id b a{color:var(--cobalt);text-decoration:underline;text-underline-offset:3px;display:inline-flex;min-height:44px;align-items:center}.hf-id b a::after{content:" →"}}.sh-rule .rplot{margin:4px 0 12px;max-width:620px}.f select{appearance:none;-webkit-appearance:none;padding-right:34px;background:#fff url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'12\' height=\'8\' viewBox=\'0 0 12 8\'%3E%3Cpath d=\'M1 1.5l5 5 5-5\' fill=\'none\' stroke=\'%23111820\' stroke-width=\'1.6\'/%3E%3C/svg%3E") no-repeat right 12px center}.f select:hover,.f input:hover{border-color:var(--ink)}'
JS = '(function(){\nvar phone=matchMedia(\'(max-width:767px)\');\n/* sortable headers: keyboard + aria-sort (the page\'s own script sorts on th click) */\nvar t=document.getElementById(\'t\');\nif(t){[].forEach.call(t.tHead.rows[0].cells,function(th){th.tabIndex=0;th.setAttribute(\'aria-sort\',\'none\');\n th.addEventListener(\'keydown\',function(e){if(e.key===\'Enter\'||e.key===\' \'){e.preventDefault();th.click()}});\n th.addEventListener(\'click\',function(){var s=th.getAttribute(\'aria-sort\')===\'ascending\'?\'descending\':\'ascending\';\n  [].forEach.call(t.tHead.rows[0].cells,function(o){o.setAttribute(\'aria-sort\',\'none\')});th.setAttribute(\'aria-sort\',s)})});}\n/* filters: fold on phones behind "Filters (n)", count active ones, clear */\nvar f=document.getElementById(\'f\');\nif(f){var cnt=document.getElementById(\'cnt\'),ids=[\'q\',\'rmin\',\'rmax\',\'wl\',\'if\',\'pr\',\'dr\',\'ct\'];\n var tg=document.createElement(\'button\');tg.type=\'button\';tg.className=\'ftg\';tg.setAttribute(\'aria-expanded\',\'true\');\n var b=document.createElement(\'button\');b.type=\'button\';b.className=\'clr\';b.textContent=\'Clear filters\';\n cnt.insertAdjacentElement(\'afterend\',b);f.insertBefore(tg,f.children[1]);\n tg.onclick=function(){var o=f.classList.toggle(\'folded\');tg.setAttribute(\'aria-expanded\',!o)};\n b.onclick=function(){ids.forEach(function(id){document.getElementById(id).value=\'\';});document.getElementById(\'q\').dispatchEvent(new Event(\'input\'));upd()};\n function upd(){var n=ids.slice(1).filter(function(id){return document.getElementById(id).value!==\'\'}).length;tg.textContent=\'Filters (\'+n+\')\';b.hidden=!ids.some(function(id){return document.getElementById(id).value!==\'\'})}\n f.addEventListener(\'input\',upd);upd();\n if(phone.matches){f.classList.add(\'folded\');tg.setAttribute(\'aria-expanded\',\'false\')}}\n/* decoder: Paste / Serial share the protocol selector; values stay when switching */\n[].forEach.call(document.querySelectorAll(\'.io-t\'),function(t,_,all){t.onclick=function(){\n [].forEach.call(all,function(o){o.setAttribute(\'aria-pressed\',o===t)});\n [].forEach.call(document.querySelectorAll(\'.io-pane\'),function(p){p.hidden=p.dataset.pane!==t.dataset.io})}});\nvar p0=document.querySelector(\'.io-pane[data-pane=serial]\');if(p0)p0.hidden=true;\n/* phone: summary (brand, model, nm, max range) or all columns of the same table */\nvar keep={\'Brand\':1,\'Model\':1,\'nm\':1,\'Max range\':1};\n[].forEach.call(document.querySelectorAll(\'.tbl\'),function(w){var tb=w.querySelector(\'table.wide\');if(!tb)return;\n var hs=[].map.call(tb.tHead.rows[0].cells,function(c){return c.textContent.trim()});\n var x=hs.map(function(h){return !keep[h]});\n [].forEach.call(tb.rows,function(r){[].forEach.call(r.cells,function(c,i){if(x[i])c.classList.add(\'x\')})});\n var v=document.createElement(\'div\');v.className=\'tview\';v.setAttribute(\'role\',\'group\');v.setAttribute(\'aria-label\',\'Table columns\');\n var b1=document.createElement(\'button\'),b2=document.createElement(\'button\');b1.type=b2.type=\'button\';\n b1.textContent=\'Summary\';b2.textContent=\'All \'+hs.length+\' columns\';v.append(b1,b2);w.parentNode.insertBefore(v,w);\n function set(s){w.classList.toggle(\'tsum\',s);b1.setAttribute(\'aria-pressed\',s);b2.setAttribute(\'aria-pressed\',!s)}\n b1.onclick=function(){set(true)};b2.onclick=function(){set(false)};set(phone.matches);});\n/* header menu: Escape closes and returns focus */\nvar m=document.querySelector(\'.hd-menu\');\nif(m)document.addEventListener(\'keydown\',function(e){if(e.key===\'Escape\'&&m.open){m.open=false;m.querySelector(\'summary\').focus()}});\n})();\n'


def apply(rel, text, rows):
    if not rel.endswith(".html"):
        return text
    kind = "db-index" if rel.replace("\\", "/") in ("docs/index.html",) else "db"
    return restyle(text, CSS, kind, rows, current="/laser-rangefinder-module-database/", js=JS)
