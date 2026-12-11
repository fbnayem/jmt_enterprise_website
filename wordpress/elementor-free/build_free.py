"""Adapt the Elementor Pro kit for a free-Elementor site (Elementor + Elementor Header & Footer Builder).

Outputs into wordpress/elementor-free/export:
  header.json / footer.json  element trees for the HFE header and footer posts
  jmt-free.css               kit CSS + replacements for Pro-only settings (per-element CSS, sticky)
Usage: python3 build_free.py <kit-dir> <templates-dir> <quote-page-id> <received-page-id>
"""
import json, sys, os, glob, re

kit, tpl, quote_id, recv_id = sys.argv[1:5]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'export')
os.makedirs(out, exist_ok=True)
extra = []

def walk(es, fn):
    for e in es:
        fn(e)
        walk(e.get('elements', []), fn)

def collect(e):
    s = e['settings']
    if 'custom_css' in s:
        extra.append(s.pop('custom_css').replace('selector', '.elementor-element.elementor-element-' + e['id']))
    if s.get('sticky'):
        s.pop('sticky')
        extra.append('.elementor-element.elementor-element-%s{position:sticky;top:96px;align-self:flex-start}' % e['id'])

# Per-element CSS in the imported pages (Pro feature) -> global CSS.
for f in glob.glob(os.path.join(kit, 'content/page/*.json')):
    walk(json.load(open(f))['content'], collect)

# Header: Pro Nav Menu -> HFE Navigation Menu; sticky handled on the HFE wrapper.
h = json.load(open(os.path.join(tpl, 'header.json')))
def head(e):
    s = e['settings']
    s.pop('sticky', None); s.pop('sticky_on', None); s.pop('sticky_offset', None); s.pop('sticky_effects_offset', None)
    if e.get('widgetType') == 'nav-menu':
        e['widgetType'] = 'navigation-menu'
        s.update({'navmenu_align': 'right', 'resp_align': 'right', 'full_width_dropdown': 'yes',
                  'submenu_icon': 'arrow', 'bg_color_menu_item': '', 'menu_last_item': 'none'})
walk(h['content'], head)
json.dump(h['content'], open(os.path.join(out, 'header.json'), 'w'))

# Footer: dynamic year (Pro) -> text editor with HFE's [hfe_current_year]; drop Pro custom attributes.
f = json.load(open(os.path.join(tpl, 'footer.json')))
def foot(e):
    s = e['settings']
    s.pop('_attributes', None)
    if '__dynamic__' in s:
        s.pop('__dynamic__')
        e['widgetType'] = 'text-editor'
        s['editor'] = '<p>&copy; [hfe_current_year] JMT Enterprise LLC. All rights reserved.</p>'
        if 'title_color' in s: s['text_color'] = s.pop('title_color')
        for k in ('title', 'header_size'): s.pop(k, None)
walk(f['content'], foot)
json.dump(f['content'], open(os.path.join(out, 'footer.json'), 'w'))

site = json.load(open(os.path.join(kit, 'site-settings.json')))['settings'].get('custom_css', '')
extra += [
    '/* Header stays at the top while scrolling (Pro sticky replacement) */',
    '#masthead{position:sticky;top:0;z-index:100}',
    '.admin-bar #masthead{top:32px}',
    '@media (max-width:782px){.admin-bar #masthead{top:0}}',
    '/* No quick-action bar on the quote and thank-you pages */',
    'body.page-id-%s .jmt-mobile-bar,body.page-id-%s .jmt-mobile-bar{display:none !important}' % (quote_id, recv_id),
]
open(os.path.join(out, 'jmt-free.css'), 'w').write(site + '\n\n/* ---- Free Elementor adaptations ---- */\n' + '\n'.join(extra) + '\n')
print('ok', len(extra), 'extra rules')
