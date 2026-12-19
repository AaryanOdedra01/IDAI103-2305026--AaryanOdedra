"""Shared presentation components. Only local assets are trusted markup."""
from base64 import b64encode
from html import escape
from pathlib import Path
import json
import streamlit as st
from .engine import markdown_export

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
PAGES = {'Field desk': 'Field Desk', 'Live AI': 'Live AI', 'Notebook': 'Notebook',
         'Sources': 'Sources', 'Validation lab': 'Validation Lab', 'About': 'About'}
LANG = {'English':'en', 'Hindi':'hi', 'Marathi':'mr', 'French':'fr'}
ICONS = ('choices','health','weather','soil','sustainable')


def safe(value):
    return escape(str(value), quote=True).replace('\n','<br>')


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def svg(name):
    return ''.join(line.strip() for line in (ASSETS/(name+'.svg')).read_text(encoding='utf-8').splitlines())


@st.cache_resource(show_spinner=False)
def stylesheet(version):
    css = (ASSETS/'style.css').read_text(encoding='utf-8')
    for face, name in [('Fraunces','fraunces'),('DM Sans','dmsans'),('Noto Sans Devanagari','notosansdevanagari')]:
        data = b64encode((ASSETS/'fonts'/(name+'.woff2')).read_bytes()).decode()
        css += ('@font-face{font-family:"'+face+'";font-display:swap;font-weight:100 900;'
                'src:url(data:font/woff2;base64,'+data+') format("woff2")}')
    for index,name in enumerate(ICONS,1):
        data = b64encode(svg(name).encode()).decode()
        css += (f'.st-key-tool button:nth-of-type({index})::before'
                '{background-image:url(data:image/svg+xml;base64,'+data+')}')
    return css


def goto(page):
    st.session_state.page=page


def header(s):
    mode = ('larger ' if s.scale=='Larger' else '')+('contrast ' if s.contrast else '')
    mode += 'reduce-motion' if s.motion=='On' else ''
    html('<style>'+stylesheet((ASSETS/'style.css').stat().st_mtime_ns)+'</style>'
         f'<a class="jump {mode}" href="#main-start">Skip to main content</a>')
    with st.container(key='navbar'):
        a,b=st.columns([1,3.3], vertical_alignment='center')
        with a:
            html('<div class="brand">'+svg('logo')+'AgroNova</div>')
        with b:
            st.radio('Main navigation', list(PAGES), key='page', format_func=PAGES.get,
                     label_visibility='collapsed', horizontal=True)
    html('<div id="main-start" tabindex="-1"></div>')


def footer():
    st.divider()
    a,b=st.columns([2,1],vertical_alignment='center')
    a.caption('AgroNova   /   Aaryan Odedra   ·   IBCP Year 1   ·   Formative Assessment 2')
    with b:
        with st.container(horizontal=True,horizontal_alignment='right'):
            st.button('Accessibility preferences', key='access', icon=':material/accessibility_new:',
                      type='tertiary',on_click=goto,args=('About',))


def hero(draft, count):
    intro = f"{safe(draft['crop'])} in {safe(draft['region'])}"
    if count:
        intro+=f" &nbsp;·&nbsp; {count} saved note"+('s' if count!=1 else '')
    html('<section class="hero">'+svg('landscape')+
         '<div class="hero-copy"><div class="kicker">Field desk &nbsp; / &nbsp; Guided planner</div>'
         '<h1>Plan your next<br><em>field visit.</em></h1>'
         f'<p>{intro}</p><a class="start" href="#focus">Plan a visit <span aria-hidden="true">↓</span></a></div></section>')


def band(label,title,subtitle,art):
    html(f'<section class="band {art}">{svg("contours")}<div class="emblem">{svg(art)}</div>'
         f'<div><div class="kicker">{safe(label)}</div><h1>{safe(title)}</h1>'
         f'<p>{safe(subtitle)}</p></div></section>')


def heading(number,title,anchor=''):
    html(f'<div class="section" id="{safe(anchor)}"><span>{safe(number)}</span><h2>{safe(title)}</h2></div>')


def source_card(source):
    s=source
    category=('forecast' if 'forecast' in s['kind'] else 'research' if 'research' in s['kind'].lower() else 'guide')
    icon={'forecast':'weather','research':'book','guide':'choices'}[category]
    html(f'<article class="source {category}"><div>{svg(icon)}</div><div>'
         f'<div class="kicker">{safe(s["id"])} &nbsp; / &nbsp; {safe(s["country"])} · {safe(s["kind"])}</div>'
         f'<h3>{safe(s["title"])}</h3><p>{safe(s["extract"])}</p>'
         f'<a href="{safe(s["url"])}" target="_blank" rel="noopener noreferrer" '
         f'aria-label="Read {safe(s["title"])} at {safe(s["publisher"])} in a new tab">'
         f'{safe(s["publisher"])} <span aria-hidden="true">↗</span></a></div></article>')


def exports(obj, key, name='field-note', markdown=None):
    if markdown is not None:
        st.download_button('Markdown',markdown,file_name='agronova-'+name+'.md',mime='text/markdown',
                           key='md-'+key,on_click='ignore',icon=':material/download:')
    st.download_button('JSON evidence',json.dumps(obj,ensure_ascii=False,indent=2),
                       file_name='agronova-'+name+'.json',mime='application/json',key='json-'+key,
                       on_click='ignore',icon=':material/download:')


def note_exports(record,key):
    exports(record,key,markdown=markdown_export(record))


def meter(done,total,label):
    percent=round(100*done/total) if total else 0
    html(f'<div class="meter"><p>{safe(label)}<strong>{done} / {total}</strong></p>'
         f'<div role="progressbar" aria-label="{safe(label)}" aria-valuemin="0" aria-valuemax="100" '
         f'aria-valuenow="{percent}"><i style="width:{percent}%"></i></div></div>')


def loading():
    html('<div class="waiting" role="status" aria-live="polite">'+svg('logo')+
         '<div><strong>Reading your field notes…</strong><br>Preparing a local response.</div></div>')


def lines(items,lang):
    return f'<ul lang="{lang}">'+''.join(f'<li>{safe(item)}</li>' for item in items)+'</ul>'
