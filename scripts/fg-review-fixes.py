#!/usr/bin/env python3
"""Facing Giants NC copy fixes (review 2026-12-14). Idempotent. Usage: fgfix.py <public-dir>"""
import pathlib, re, sys
DOMAIN = 'https://facinggiantsnc.org'
root = pathlib.Path(sys.argv[1]).resolve()
counts = {}
def bump(k): counts[k] = counts.get(k, 0) + 1
DONATE = ('<div class="entry-content">\n<p style="text-align:center">Donate towards one of our many programs!</p>\n'
          '<form action="https://www.paypal.com/cgi-bin/webscr" method="post" target="_top" style="text-align:center">'
          '<input type="hidden" name="cmd" value="_s-xclick" /><input type="hidden" name="hosted_button_id" value="JSJ3BNSLX4M4A" />'
          '<input type="image" src="https://www.paypalobjects.com/en_US/i/btn/btn_donateCC_LG.gif" border="0" name="submit" alt="Donate with PayPal button" style="display:inline-block;width:147px!important;max-width:100%;height:auto!important;border:0" />'
          '</form>\n')
FOOTCSS = '<style id="ffc-fg-footer">#ffc-standard-footer{background:#000!important;color:#fff!important;font-family:Abel,sans-serif!important}</style>'
for p in root.rglob('*.html'):
    rel = p.relative_to(root)
    if rel.parts[0] in ('_next', '_ffc-assets'): continue
    s = p.read_text(encoding='utf-8', errors='surrogateescape'); o = s
    depth = len(rel.parts) - 1
    # B1 donate page: raw WPBakery shortcode text -> the PayPal button that works on Get Involved
    if rel.parts[0] == 'donate' and '[vc_row' in s:
        i = s.find('<div class="entry-content">'); j = s.find('</div>', i)
        if i > 0 and '[vc_row' in s[i:j]:
            s = s[:i] + DONATE + s[j:]; bump('donate')
    # B2 Admissions link
    s2 = re.sub(r'href="([^"]*?)y-e-l-admissions/[^"]*"', lambda m: 'href="%syel-admissions/index.html"' % ('../' * depth or ''), s)
    if s2 != s: bump('admissions'); s = s2
    # B4 email typo
    s2 = s.replace('facinggiansnc.org', 'facinggiantsnc.org')
    if s2 != s: bump('email-typo'); s = s2
    # B6 empty home title
    s2 = re.sub(r'<title>\s*\|\s*Facing Giants\s*</title>', '<title>Facing Giants</title>', s)
    if s2 != s: bump('title'); s = s2
    # A5 FFC strip matches the black footer
    if 'id="ffc-standard-footer"' in s and 'ffc-fg-footer' not in s and '</head>' in s:
        s = s.replace('</head>', FOOTCSS + '</head>', 1); bump('footer')
    # A7 WooCommerce order attribution (sets sbjs_* cookies before consent)
    s2 = re.sub(r'<script[^>]*(?:sourcebuster|order-attribution|wc-order-attribution)[^>]*>.*?</script>\s*', '', s, flags=re.S)
    s2 = re.sub(r'(var wc_order_attribution = \{"params":\{[^}]*"allowTracking":)true', r'\1false', s2)
    if s2 != s: bump('sourcebuster'); s = s2
    # A9 canonical absolute on the real domain
    page = '/' + '/'.join(rel.parts[:-1]) + ('/' if depth else '')
    if rel.name != 'index.html': page = '/' + str(rel)
    s2 = re.sub(r'<link rel=["\']canonical["\'] href=["\'][^"\']*["\']', '<link rel="canonical" href="%s%s"' % (DOMAIN, page), s)
    if s2 != s: bump('canonical'); s = s2
    if s != o:
        p.write_text(s, encoding='utf-8', errors='surrogateescape'); bump('files')
print(counts)
