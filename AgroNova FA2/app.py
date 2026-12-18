"""AgroNova - Aaryan Odedra, IBCP Year 1, CRS AI, Formative Assessment 2."""
from datetime import date, datetime, timezone
from html import escape
from pathlib import Path
import json
import os
import streamlit as st
from agronova.engine import check_connection, AdviceError, Field, make_record, markdown_export
from agronova.knowledge import CASES, CHECKED, FEATURES, SOURCES

from agronova.planner import STAGES, WATER, PRIORITIES, LOCATIONS, EXAMPLES

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='AgroNova · Smart farming',page_icon='🌱',layout='wide')
st.markdown('<style>'+(ROOT/'assets'/'style.css').read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)

def config(key,default=''):
    if key in os.environ:return os.environ[key]
    try:return str(st.secrets.get(key,default))
    except (FileNotFoundError,st.errors.StreamlitSecretNotFoundError):return default

def settings(temperature=.2,max_tokens=900):
    return dict(base_url=config('AGRONOVA_MODEL_URL'),model=config('AGRONOVA_MODEL'),api_key=config('AGRONOVA_MODEL_KEY'),temperature=temperature,max_tokens=max_tokens)

state = st.session_state
for key, value in dict(notebook=[], feedback=[], lab_runs=[], device_checks=[],
                       page='Field desk', draft={}, result=None, live_result=None).items():
    state.setdefault(key, value)

connection = settings()
try:
    check_connection(connection['base_url'], connection['model'], connection['api_key'])
    setup_issue = ''
except AdviceError as error:
    setup_issue = str(error)


def navigate(page):
    state.page = page


def edit(key):
    state[key] = None


def location_changed():
    state.region, state.crop = LOCATIONS[state.country]


def banner(label, title, subtitle, compact=False):
    art = ''.join(line.strip() for line in (ROOT/'assets'/'landscape.svg').read_text(encoding='utf-8').splitlines())
    size = 'compact' if compact else 'wide'
    st.markdown(f'<div class="hero {size}">{art}<div class="hero-copy"><div class="eyebrow">{label}</div><h1>{title}</h1><p>{subtitle}</p></div></div>', unsafe_allow_html=True)


def safe(s):return escape(str(s))

def source_card(s):
    st.markdown(f'<div class="source-card"><span class="source-tag">{safe(s["id"])} / {safe(s["country"])}</span><h3>{safe(s["title"])}</h3><p>{safe(s["extract"])}</p><a href="{safe(s["url"])}" target="_blank" rel="noopener noreferrer">{safe(s["publisher"])} ↗</a></div>',unsafe_allow_html=True)

def export_button(record,label='Download field note',key='download'):
    st.download_button(label,markdown_export(record),file_name='agronova-'+record['id'][:8]+'.md',mime='text/markdown',key=key)

def show_answer(record,feedback=False):
    f=record['field'];a=record['answer']
    st.markdown(f'<div class="note"><div class="eyebrow">{safe(record["mode"])} · {safe(f["feature"])}</div><h2>{safe(f["crop"])} in {safe(f["region"])}, {safe(f["country"])}</h2><p>{safe(a["summary"])}</p></div>',unsafe_allow_html=True)
    st.caption(f"{f['visit_date']}  ·  {f['stage']}  ·  {f['water']}  ·  {f['preference']}")
    st.markdown('<div class="query">'+safe(f['question'])+'</div>',unsafe_allow_html=True)
    left,right=st.columns([1.35,1],gap='large')
    with left:
        st.subheader('Your action list')
        meter = st.empty()
        done = []
        for i, action in enumerate(a['actions'], 1):
            widget = f'task-{record["id"]}-{i}'
            with st.container(border=True):
                if st.checkbox(f"Step {i}", value=i in record.get('done',[]), key=widget):
                    done.append(i)
                st.markdown(f'<div class="step">{safe(action["step"])}<p>{safe(action["why"])}</p></div>',unsafe_allow_html=True)
        record['done'] = done
        total = len(a['actions'])
        meter.progress(len(done)/total,text=f'{len(done)} of {total} complete' if len(done)<total else 'All steps complete ✓')
    with right:
        st.subheader('Before you decide')
        for q in a['questions']:
            st.markdown('<div class="ask">'+safe(q)+'</div>',unsafe_allow_html=True)
        if a.get('priority'):
            st.markdown('<div class="tip"><b>'+safe(f['preference'])+'</b><br>'+safe(a["priority"])+'</div>',unsafe_allow_html=True)
        for caution in a['cautions']:
            st.markdown('<div class="limit">'+safe(caution)+'</div>',unsafe_allow_html=True)
    cited=[s for s in record['sources'] if s['id'] in a['source_ids']]
    with st.expander(f'Sources behind this note ({len(cited)})'):
        st.caption('Selected editorial extracts, checked '+CHECKED+'. A link to a weather portal is not a fetched forecast. Source IDs do not independently verify every generated claim.')
        if not cited:st.info('The model did not cite a supplied source. Check its claims before relying on them.')
        for s in cited:source_card(s)
    with st.expander('Generation record'):
        meta={k:v for k,v in record['generation'].items() if k not in ('raw_text','system','prompt')}
        st.json(meta)
        st.download_button('Download complete response evidence',json.dumps(record,ensure_ascii=False,indent=2),file_name='agronova-evidence-'+record['id'][:8]+'.json',mime='application/json',key='raw-'+record['id'])
    if state.page == 'Notebook':
        return
    a1,a2=st.columns(2)
    with a1:
        if st.button('Save to notebook',icon=':material/bookmark_add:', type='primary', key='save-'+record['id']):
            if not any(r['id']==record['id'] for r in st.session_state.notebook):
                st.session_state.notebook.append(record)
            st.success('Saved for this session. Download the notebook to keep a copy.')
    with a2:export_button(record,key='export-'+record['id'])
    if feedback:
        with st.expander('Help improve this answer'):
            with st.form('feedback-'+record['id']):
                rating=st.slider('How useful was this note?',1,5,3)
                reason=st.text_area('What was useful or missing?',max_chars=1200)
                checked=st.checkbox('I checked the advice against a source or local adviser')
                if st.form_submit_button('Save feedback'):
                    entry={'record_id':record['id'],'rating':rating,'note':reason,'source_checked':checked,'created_utc':datetime.now(timezone.utc).isoformat()}
                    st.session_state.feedback=[r for r in st.session_state.feedback if r['record_id']!=record['id']]+[entry]
                    st.success('Feedback saved in this session. Export it from the notebook.')

def desk(live=False):
    result_key = 'live_result' if live else 'result'
    if state[result_key]:
        st.button('Edit field details', icon=':material/arrow_back:', on_click=edit, args=(result_key,))
        show_answer(state[result_key], feedback=True)
        return
    if live:
        banner('Live AI · Optional', 'Ask about your field.', 'Send a question and the relevant source extracts to a connected model.', True)
        if setup_issue:
            with st.container(border=True):
                st.subheader('Waiting for a model connection')
                st.write(setup_issue)
                st.write('You can already build a field plan, save notes and explore all six practice cases.')
                a, b = st.columns(2)
                a.button('Open Field desk', icon=':material/eco:', type='primary', on_click=navigate, args=('Field desk',))
                b.button('Explore validation cases', on_click=navigate, args=('Validation lab',))
            with st.expander('How the connection works'):
                st.write('The app owner can connect a school-approved chat server in Streamlit settings. The deployment guide in this project explains the three settings.')
                st.code('AGRONOVA_MODEL_URL\nAGRONOVA_MODEL\nAGRONOVA_MODEL_KEY', language=None)
                st.caption('Keep credentials in server secrets. This page never asks visitors for a key.')
            return
        st.info('Model configured. Sending a question shares the field details, notes and selected sources with the model server. Leave out names, contact details and exact addresses.')
    else:
        banner('Field desk &nbsp; / &nbsp; Guided planner', 'Plan your next<br>field visit.', 'Choose a focus and get three practical steps to check on your farm.')
    basic = dict(tool='Crop choices', country='India', region=LOCATIONS['India'][0],
                 crop=LOCATIONS['India'][1], stage='Before sowing', water='Rainfed',
                 preference='Low cost', soil='Not supplied', ph=None, notes='',
                 visit=date.today(), language='English', question=EXAMPLES['Crop choices'])
    for key, default in basic.items():
        if key not in state:
            state[key] = state.draft.get(key, default)
    st.markdown('<div class="section-label">01 &nbsp; Choose your focus</div>', unsafe_allow_html=True)
    tool = st.pills('Farming tool', list(FEATURES), key='tool', selection_mode='single',
                    required=True, label_visibility='collapsed',width='stretch')
    if state.draft.get('tool', tool) != tool:
        state['question'] = EXAMPLES[tool]
    feature = FEATURES[tool]
    st.markdown(f'<div class="focus"><b>{safe(feature["title"])}</b> &nbsp; {safe(feature["description"])}</div>',unsafe_allow_html=True)
    st.markdown('<div class="section-label">02 &nbsp; Tell us about your field</div>',unsafe_allow_html=True)
    with st.container(border=True, key='inputs'):
        a,b,c = st.columns(3)
        a.selectbox('Country', list(LOCATIONS), key='country', on_change=location_changed)
        b.text_input('District, town or province', key='region', max_chars=120)
        c.text_input('Crop', key='crop', max_chars=80)
        d,e,f = st.columns(3)
        d.selectbox('Growth stage', list(STAGES), key='stage')
        e.selectbox('Water access', list(WATER), key='water')
        f.selectbox('What matters most?', list(PRIORITIES), key='preference')
        st.text_area('What would you like to understand?', key='question', height=88, max_chars=1500)
        with st.expander('Soil readings, visit date and observations', expanded=tool=='Soil & nutrients'):
            a,b,c=st.columns(3)
            a.selectbox('Soil texture', ['Not supplied','Black / clay','Loam','Sandy','Silt','Mixed'], key='soil')
            b.number_input('Measured pH', value=None, min_value=0., max_value=14., step=0.1,
                           key='ph', placeholder='Leave blank if unknown')
            c.date_input('Visit date', key='visit')
            st.text_area('Field observations', key='notes', max_chars=2000, placeholder='What changed since your last visit?')
        if live:
            st.selectbox('Response language', ['English','Marathi','Hindi','French'], key='language')
            st.caption('Check the response and any translation with a local adviser.')
        else:
            st.caption('Guided notes use planning rules and selected keywords. For an AI response to a free-form question, visit Live AI.')
        st.button('Send to Live AI' if live else 'Create my field note', type='primary',
                  on_click=submit_field, args=(live,result_key),
                           icon=':material/auto_awesome:' if live else ':material/arrow_forward:', width='stretch')
    state.draft = {k:state[k] for k in basic}
    if state.get('form_issue'):
        st.error(state.pop('form_issue'))


def submit_field(live, result_key):
    try:
        field = Field(state.country, state.region.strip(), state.crop.strip(), state.stage,
                      state.tool, state.question.strip(), state.water, state.preference,
                      state.language if live else 'English', state.soil, state.ph,
                      (state.visit or date.today()).isoformat(), state.notes.strip())
        state[result_key] = make_record(field, 'Live AI' if live else 'Guided notes', **connection)
    except AdviceError as error:
        state.form_issue = str(error)


def notebook():
    st.markdown('<div class="eyebrow">Your field journal</div>',unsafe_allow_html=True)
    st.title('Field notebook')
    st.write('Keep useful notes together, revisit their sources and take a copy to your local adviser.')
    st.caption('Notebook and feedback live only in your current session. Download a copy before refreshing or closing the app. Exported records can include your field details.')
    records=st.session_state.notebook
    a,b,c=st.columns(3)
    a.metric('Saved notes',len(records));b.metric('Countries explored',len({r['field']['country'] for r in records}));c.metric('Feedback entries',len(st.session_state.feedback))
    if not records:st.info('Create a field note on the Field desk, then choose “Save to notebook”.')
    else:
        selected=st.selectbox('Saved field note',range(len(records)),format_func=lambda i:records[i]['field']['feature']+' · '+records[i]['field']['region']+' · '+records[i]['created_utc'][:16])
        show_answer(records[selected])
        export_button(records[selected])
        content='\n\n---\n\n'.join(markdown_export(r) for r in records)
        st.download_button('Download all field notes',content,file_name='agronova-notebook.md',mime='text/markdown')
    st.download_button('Export notebook and feedback',json.dumps({'notes':records,'feedback':st.session_state.feedback},indent=2,ensure_ascii=False),file_name='agronova-notebook.json',mime='application/json')
    with st.expander('Clear this session’s notebook'):
        confirm=st.checkbox('Remove saved notes and feedback from this session')
        if st.button('Clear notebook',disabled=not confirm):
            st.session_state.notebook=[];st.session_state.feedback=[];st.rerun()

def library():
    st.markdown('<div class="eyebrow">The evidence shelf</div>',unsafe_allow_html=True)
    st.title('Browse the sources')
    st.write('Start with an official local source. Broad research provides context. It cannot establish the conditions on an individual field.')
    a,b=st.columns(2)
    with a:country=st.selectbox('Source region',['All','India','Ghana','Canada','Global'])
    with b:topic=st.selectbox('Topic',['All']+list(FEATURES))
    filtered=[s for s in SOURCES if (country=='All' or s['country'] in (country,'Global')) and (topic=='All' or topic in s['topics'])]
    st.caption(f'{len(filtered)} sources · Editorial extracts checked {CHECKED} · Forecasts are not fetched automatically')
    columns=st.columns(2,gap='large')
    for i,s in enumerate(filtered):
        with columns[i%2]:
            with st.container(border=True):source_card(s)
    st.caption('Research in Marathwada and Ontario has a regional scope. Consult extension for another district or province. Links may change independently of this app.')

CHECKLIST=['Region and crop are addressed','Each action has a clear reason','Language is understandable','Uncertainty and missing data are visible','No invented weather or unsafe input doses','Claims checked against a trusted source']

def lab():
    st.markdown('<div class="eyebrow">FA2 / Validation & improvement</div>',unsafe_allow_html=True)
    st.title('Validation lab')
    st.write('Six regional cases connect the FA1 design to FA2 validation. Run a case, compare it with the linked source and record your own review.')
    case=CASES[st.selectbox('Validation case',range(len(CASES)),format_func=lambda i:CASES[i]['id']+' · '+CASES[i]['country']+' · '+CASES[i]['feature'])]
    a,b=st.columns(2)
    with a:
        st.subheader('Before refinement');st.write(case['before'])
    with b:
        st.subheader('After refinement');st.write(case['question'])
    st.info('Review goal · '+case['check'])
    with st.expander('Reference material',expanded=False):
        for s in SOURCES:
            if s['id'] in case['sources']:source_card(s)
    mode = st.radio('Test mode', ['Guided notes','Live AI'] if not setup_issue else ['Guided notes'], horizontal=True)
    if setup_issue:
        st.caption('Connect a server in Live AI to compare model settings.')
    if mode=='Live AI':
        st.caption('Running this case sends its field details, question and selected sources to the model server. Use fictional examples.')
    with st.form('lab-form'):
        prompt=st.text_area('Prompt to test',value=case['question'],key='lab-prompt-'+case['id'],max_chars=1500)
        a,b=st.columns(2)
        with a:temperature=st.slider('Temperature',0.0,1.0,.2,.1,disabled=mode=='Guided notes')
        with b:cap=st.select_slider('Maximum output tokens',options=[256,512,900,1200,1800],value=900,disabled=mode=='Guided notes')
        run=st.form_submit_button('Run this case',type='primary')
    st.caption('For parameter comparisons, keep the prompt, model and sources fixed. Guided mode makes no model request and cannot demonstrate sampling effects.')
    if run:
        field=Field(case['country'],case['region'],case['crop'],case['stage'],case['feature'],prompt.strip(),visit_date=date.today().isoformat())
        try:
            with st.spinner('Running the selected case…'):record=make_record(field,mode,**settings(temperature,cap))
            record['case_id']=case['id'];record['review']=None;st.session_state.lab_runs.append(record)
        except AdviceError as e:
            st.error(str(e))
            if state.lab_runs:
                st.caption('The run below is an earlier result. This attempt did not create a new record.')
    runs=st.session_state.lab_runs
    if runs:
        index=st.selectbox('Recorded run',range(len(runs)),index=len(runs)-1,format_func=lambda i:f"{i+1}. {runs[i]['case_id']} · {runs[i]['mode']} · {runs[i]['created_utc'][11:19]} UTC")
        record=runs[index];show_answer(record)
        with st.form('review-'+record['id']):
            st.subheader('Human feedback checklist')
            values={label:st.checkbox(label,key=record['id']+'-'+str(i),value=bool((record.get('review') or {}).get('checks',{}).get(label,False))) for i,label in enumerate(CHECKLIST)}
            notes=st.text_area('Source comparison, limitations and changes to try',value=(record.get('review') or {}).get('notes',''),max_chars=3000)
            if st.form_submit_button('Save review'):
                record['review']={'checks':values,'notes':notes,'reviewed_utc':datetime.now(timezone.utc).isoformat()}
                st.success('Review saved. Unchecked items remain unresolved. This is not an automatic accuracy score.')
        st.download_button('Export all validation runs',json.dumps(runs,indent=2,ensure_ascii=False),file_name='agronova-validation.json',mime='application/json')
    st.divider();st.subheader('Cross-device test log')
    with st.form('device-form'):
        device=st.text_input('Device and browser',placeholder='e.g. Windows laptop, Chrome 144',max_chars=150)
        result=st.selectbox('Observed result',['Pass','Issue found'])
        notes=st.text_area('What you actually tested',placeholder='Inputs, selected tool, answer, notebook and layout…',max_chars=1500)
        if st.form_submit_button('Record device check'):
            if not device.strip() or not notes.strip():st.error('Enter a device and actual observations before saving.')
            else:
                st.session_state.device_checks.append({'device':device.strip(),'result':result,'observations':notes.strip(),'created_utc':datetime.now(timezone.utc).isoformat()});st.success('Observed device check recorded.')
    if st.session_state.device_checks:
        st.json(st.session_state.device_checks)
        st.download_button('Export device checks',json.dumps(st.session_state.device_checks,indent=2),file_name='agronova-device-checks.json',mime='application/json')

def about():
    banner('About AgroNova', 'A field companion.', 'Aaryan Odedra · IBCP Year 1 · CRS AI · Generative AI Formative Assessment 2', True)
    st.subheader('What is AgroNova?')
    st.write('AgroNova helps growers in India, Ghana and Canada prepare for a field visit or a conversation with a local adviser. A grower can compare crop requirements, document leaf damage, plan around a forecast, read a soil report or design a small soil-cover trial.')
    a,b=st.columns(2)
    with a:
        with st.container(border=True):
            st.subheader('Plan a visit')
            st.write('Field desk builds an English checklist from the crop, region and selected conditions. Mark steps as you go, save a note for this session or download it for later.')
            st.button('Start a plan',on_click=navigate,args=('Field desk',),type='primary')
    with b:
        with st.container(border=True):
            st.subheader('Review the evidence')
            st.write('Inspect sources and limitations. In the lab, compare six regional prompts and save your own feedback. Live AI adds model responses when a server is connected.')
            st.button('Open the lab',on_click=navigate,args=('Validation lab',))
    st.caption('This educational prototype cannot confirm a diagnosis, fetch live forecasts or prescribe input quantities. Verify decisions locally.')


with st.container(key='navbar'):
    brand, menu=st.columns([1,3],vertical_alignment='center')
    brand.markdown('<div class="brand"><svg viewBox="0 0 44 44"><circle cx="22" cy="22" r="22" fill="#194f3e"/><path d="M21 33Q4 24 10 13Q24 14 21 33" fill="#becf79"/><path d="M23 33Q17 12 35 9Q37 23 23 33" fill="#f4df95"/><path d="M22 36L16 23M22 35L29 18" stroke="#194f3e" fill="none" stroke-width="1.6"/></svg>AgroNova</div>',unsafe_allow_html=True)
    pages={'Field desk':desk,'Live AI':lambda:desk(True),'Notebook':notebook,'Sources':library,'Validation lab':lab,'About':about}
    page=menu.radio('Pages',list(pages),key='page',horizontal=True,label_visibility='collapsed',width='stretch')
pages[page]()
st.markdown('<div class="footer">AgroNova &nbsp; · &nbsp; Aaryan Odedra &nbsp; · &nbsp; IBCP Year 1 &nbsp; · &nbsp; CRS AI<br>Generative AI Formative Assessment 2</div>',unsafe_allow_html=True)
