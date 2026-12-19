"""AgroNova · Aaryan Odedra · IBCP Year 1 · CRS Artificial Intelligence · FA2."""
from dataclasses import asdict
from datetime import date, datetime, timezone
from pathlib import Path
from uuid import uuid4
import json
import sys

import streamlit as st

ROOT = Path(__file__).resolve().parent
# A repository checkout may contain a second package above this application.
if sys.path[0] != str(ROOT):
    sys.path.insert(0, str(ROOT))

from agronova import ui
from agronova.engine import (Field, AdviceError, DEPTH, QUESTION_LIMIT, NOTES_LIMIT,
                             make_record, markdown_export)
from agronova.knowledge import FEATURES, SOURCES, CASES, CHECKED
from agronova.planner import LOCATIONS, STAGES, WATER, PRIORITIES, EXAMPLES
from agronova.session import initialize, consult, reject_private, normalize
from agronova.ui import safe, html, heading, band, meter, goto

st.set_page_config(page_title='AgroNova · Smart farming assistant', layout='wide',
                   page_icon=':material/eco:')


def timestamp():
    return datetime.now(timezone.utc).isoformat()


s = st.session_state
initialize(s)
# Public guided preview. No credentials or model requests.
connection = dict(base_url='',model='',api_key='')
ready = False

if not s.draft:
    s.draft=dict(country='India',region=LOCATIONS['India'][0],crop=LOCATIONS['India'][1],
                 stage='Before sowing',tool='Crop choices',water='Rainfed',preference='Low cost',
                 language='English',soil='Not supplied',ph=None,visit_date=date.today(),
                 notes='',question=EXAMPLES['Crop choices'],depth='Balanced')


def changed(key):
    if key in ('tool','live_topic'):
        selected=s[key] or s.draft['tool']
        if selected!=s.draft['tool']:
            s.draft['question']=s.question=EXAMPLES[selected]
            s.draft['ask']=s.ask=EXAMPLES[selected]
        s.draft['tool']=selected
        return
    if key=='country':
        s.region,s.crop=LOCATIONS[s.country]
        s.draft.update(region=s.region,crop=s.crop)
    s.draft[key]=s[key]


def bind(key):
    s.setdefault(key,s.draft.get(key,''))
    return dict(key=key,on_change=changed,args=(key,))


def field(question,live=False):
    d=s.draft
    f=Field(d['country'],d['region'].strip(),d['crop'].strip(),d['stage'],d['tool'],
            question.strip(),d['water'],d['preference'],d['language'] if live else 'English',
            d['soil'],d['ph'],str(d['visit_date'] or 'Not supplied'),d['notes'].strip())
    reject_private(f,connection['api_key'])
    f.validate()
    return f


def profile(live=False):
    a,b,c=st.columns(3)
    a.selectbox('Country',list(LOCATIONS),**bind('country'))
    b.text_input('District or region',max_chars=120,**bind('region'))
    c.text_input('Crop type',max_chars=80,**bind('crop'))
    a,b,c=st.columns(3)
    a.selectbox('Growth stage',list(STAGES),**bind('stage'))
    b.selectbox('Water availability',list(WATER),**bind('water'))
    c.selectbox('Farming priorities',list(PRIORITIES),**bind('preference'))
    if live:
        a,b=st.columns(2)
        a.selectbox('Focus area',list(FEATURES),format_func=str.title,key='live_topic',
                    index=list(FEATURES).index(s.draft['tool']),on_change=changed,args=('live_topic',))
        b.selectbox('Response language',list(ui.LANG),**bind('language'))


def readings():
    a,b,c=st.columns(3)
    a.selectbox('Soil texture',['Not supplied','Black / clay','Loam','Sandy','Silt','Mixed'],**bind('soil'))
    b.number_input('Soil pH',min_value=0.,max_value=14.,value=None,step=0.1,format='%.1f',
                   placeholder='Unmeasured',**bind('ph'))
    c.date_input('Visit date',**bind('visit_date'))
    st.text_area('Field observations',placeholder='Record what you observed and when.',
                 max_chars=NOTES_LIMIT,**bind('notes'))


def store_record(r):
    s.notebook[:]=[r]+[x for x in s.notebook if x['id']!=r['id']]
    s.selected_note=r['id']


def update_steps(record,key,index):
    done=set(record.get('done',[]))
    if s[key]:
        done.add(index)
    else:
        done.discard(index)
    for obj in [record,s.result,*s.notebook,*s.turns]:
        if obj and obj['id']==record['id']:
            obj['done']=sorted(done)


def prefill(text):
    s.draft['ask']=s.ask=text


def feedback(record,prefix):
    with st.expander('Review this answer'):
        rating=st.radio('How useful was this?', ['Useful','Partly useful','Needs work'],
                        horizontal=True,key='rating-'+prefix)
        note=st.text_area('What was useful or missing?',key='feedback-'+prefix,max_chars=1000)
        if st.button('Save feedback',key='send-feedback-'+prefix):
            if private(note):
                st.error('Remove credentials from your comments.')
            else:
                s.feedback.append(dict(note_id=record['id'],rating=rating,comment=note.strip(),
                                       created_utc=timestamp(),crop=record['field']['crop']))
                st.success('Feedback saved in Notebook.')


def private(text):
    try:
        reject_private(Field('','','','','',text),connection['api_key'])
        return False
    except AdviceError:
        return True


def show_answer(r,where):
    a,f,g=r['answer'],r['field'],r.get('generation',{})
    lang=ui.LANG.get(f.get('language'),'en')
    key=where+'-'+r['id']
    live=r['mode']=='Live AI'
    if g.get('cached'):
        st.caption('Cached from this session · No new request')
    html(f'<article class="answer" lang="{lang}"><div class="kicker" lang="en">'
         f'{safe(r["mode"])} &nbsp; / &nbsp; {safe(f["feature"])}</div>'
         f'<h2>{safe(f["crop"])} in {safe(f["region"])}, {safe(f["country"])}</h2>'
         f'<p>{safe(a["summary"])}</p></article>')
    st.caption('   ·   '.join(str(f.get(k,'')) for k in ('visit_date','stage','water','preference','language')))
    if a.get('explanation') or a.get('sections'):
        with st.expander('Detailed Explanation & Comparison',expanded=g.get('depth')=='Detailed'):
            if a.get('explanation'):
                html(f'<p lang="{lang}">{safe(a["explanation"])}</p>')
            for part in a.get('sections',[]):
                html(f'<section lang="{lang}"><h3>{safe(part["title"])}</h3><p>{safe(part["body"])}</p></section>')
    left,right=st.columns([1.5,1],gap='large')
    with left:
        html('<h2>Step-by-step action plan</h2>')
        tasks=a.get('actions',[])
        done=r.get('done',[])
        if tasks:
            meter(len(done),len(tasks),'Completed steps')
        else:
            st.caption('No steps were included. Ask which observations would help you decide.')
        for i,task in enumerate(tasks,1):
            ck=f'step-{key}-{i}'
            with st.container(border=True):
                st.checkbox(f'Step {i}',value=i in done,key=ck,on_change=update_steps,args=(r,ck,i))
                why=('<p><b lang="en">Why this helps</b> &nbsp;'+safe(task['why'])+'</p>') if task.get('why') else ''
                check=('<p><b lang="en">Check</b> &nbsp;'+safe(task['check'])+'</p>') if task.get('check') else ''
                html(f'<div class="task" lang="{lang}"><h3>{safe(task["step"])}</h3>{why}{check}</div>')
    with right:
        if a.get('questions'):
            html('<h2>Before you decide</h2>'+ui.lines(a['questions'],lang))
        if a.get('priority'):
            html('<p class="priority">'+safe(a['priority'])+'</p>')
        html('<aside class="caution"><h3>Agricultural precautions &amp; uncertainties</h3>'+
             ui.lines(a.get('cautions',[]),lang)+'</aside>')
    used=[x for x in r.get('sources',[]) if x['id'] in a.get('source_ids',[])]
    if used:
        with st.expander(f'Supporting references ({len(used)})'):
            for source in used:
                ui.source_card(source)
    else:
        st.caption('No supplied references cited. Verify general guidance with a local adviser.')
    if where=='live' and a.get('suggested_followups'):
        html('<h3>Suggested follow-up questions</h3>')
        with st.container(key='suggestions'):
            for i,text in enumerate(a['suggested_followups']):
                st.button(text,key=f'suggest-{i}',icon=':material/subdirectory_arrow_right:',
                          on_click=prefill,args=(text,))
    if live and where=='live' and len(s.turns)>1:
        with st.expander('Download this conversation'):
            ui.exports(s.turns,'thread','conversation','\n\n---\n\n'.join(markdown_export(t) for t in s.turns))
    if where!='lab':
        with st.container(horizontal=True):
            if where!='journal':
                st.button('Save to Notebook',key='save-'+key,icon=':material/bookmark_add:',
                          type='primary',on_click=store_record,args=(r,))
            ui.note_exports(r,key)
            if where=='live':
                st.button('Regenerate',icon=':material/refresh:',disabled=not ready or s.busy,
                          on_click=queue,args=('regenerate',))
        if where!='journal' and any(n['id']==r['id'] for n in s.notebook):
            st.caption('✓ Saved in this session’s Notebook')
        feedback(r,key)


def create_plan():
    try:
        s.result=make_record(field(s.draft['question']))
    except AdviceError as err:
        s.issue=str(err)


def desk():
    if s.result:
        band('Field desk  /  Guided plan','Your field note','Check off each step as you go.','choices')
        st.button('Edit field details',icon=':material/arrow_back:',on_click=s.update,args=({'result':None},))
        html('<p class="prompt">'+safe(s.result['field']['question'])+'</p>')
        show_answer(s.result,'desk')
        return
    ui.hero(s.draft,len(s.notebook))
    heading('01','Choose a focus','focus')
    st.pills('Farming tool',list(FEATURES),format_func=str.title,selection_mode='single',
             required=True,label_visibility='collapsed',width='stretch',default=s.draft['tool'],
             key='tool',on_change=changed,args=('tool',))
    s.draft['tool']=s.tool or s.draft['tool']
    feature=FEATURES[s.draft['tool']]
    html('<p class="hint">'+safe(feature['description'])+'</p>')
    heading('02','Tell us about your field')
    with st.container(border=True,key='details'):
        profile()
        with st.expander('Soil readings, visit date and observations'):
            readings()
        st.text_area('What would you like to understand?',max_chars=QUESTION_LIMIT,**bind('question'))
        a,b=st.columns([2,1],vertical_alignment='center')
        a.caption('Guided plans use the built-in library. No model request or sign-in is needed.')
        b.button('Create my field note',type='primary',on_click=create_plan,width='stretch',icon=':material/edit_note:')
        if s.get('issue'):
            st.error(s.pop('issue'))


def start_new():
    s.turns=[]
    s.pop('live_error',None)
    prefill('')


def queue(action):
    if not s.busy and not s.get('pending'):
        s.pending=action


def run_live(action):
    regenerate=action=='regenerate'
    try:
        if regenerate:
            last=s.turns[-1]
            f=Field(**last['field'])
            depth=last['generation'].get('depth','Balanced')
        else:
            f=field(s.draft['ask'],True)
            depth=s.draft['depth']
        same=bool(s.turns and normalize(s.turns[-1]['field'])==normalize(asdict(f)))
        history=s.turns[:-1] if same else s.turns
        result=consult(s,f,connection,depth,history,regenerate=regenerate)
        if same:
            if result['id']==s.turns[-1]['id']:
                result['done']=s.turns[-1].get('done',[])
            s.turns[-1]=result
        else:
            s.turns.append(result)
        s.pop('live_error',None)
        s.clear_ask=True
    except AdviceError as err:
        s.live_error=str(err)


def live():
    band('Live AI  /  Preview','Ask about your field','This preview uses the built-in planning library.','chat')
    st.info('Live AI is unavailable in this preview. Field Desk can still create a checklist from your field details.')
    a,b=st.columns(2)
    a.button('Open Field desk',type='primary',on_click=goto,args=('Field desk',))
    b.button('Try the six guided cases',on_click=goto,args=('Validation lab',))


def clear_session():
    s.clear()


def notebook():
    band('Notebook  /  Session journal','Your field notes','Save a copy before closing or refreshing this tab.','book')
    notes=s.notebook
    tasks=sum(len(r['answer']['actions']) for r in notes)
    done=sum(len(r.get('done',[])) for r in notes)
    stats=[('Saved notes',len(notes)),('Countries explored',len({r['field']['country'] for r in notes})),
           ('Tasks completed',f'{round(done*100/tasks) if tasks else 0}%'),('Feedback entries',len(s.feedback))]
    with st.container(key='summary'):
        for col,(label,value) in zip(st.columns(4),stats):
            col.metric(label,value)
        meter(done,tasks,'All saved tasks')
    if not notes:
        html('<h2>Keep a record of your next visit</h2><p>Create a field note or a local consultation and choose <b>Save to Notebook</b> to see it here.</p>')
        st.button('Plan a visit',type='primary',on_click=goto,args=('Field desk',))
    else:
        a,b,c=st.columns([2,1,1])
        term=a.text_input('Search notes',max_chars=100).casefold().strip()
        mode=b.selectbox('Note type',['All','Guided notes','Live AI'])
        country=c.selectbox('Country',['All',*LOCATIONS])
        saved=[r for r in notes if mode in ('All',r['mode']) and country in ('All',r['field']['country'])
               and term in (str(r['field'])+' '+r['answer']['summary']).casefold()]
        if not saved:
            st.info('No notes match. Try another crop or reset the filters.')
        for r in saved:
            f=r['field']
            with st.container(border=True):
                a,b=st.columns([2,1],vertical_alignment='center')
                with a:
                    html(f'<div class="kicker">{safe(r["mode"])} &nbsp; / &nbsp; {safe(f.get("visit_date",""))}</div>'
                         f'<h3>{safe(f["crop"])} · {safe(f["region"])}</h3><p>{safe(f["question"][:180])}</p>')
                with b:
                    meter(len(r.get('done',[])),len(r['answer']['actions']),'Completed')
                    opened=s.selected_note==r['id']
                    st.button('Close note' if opened else 'Read note',key='open-'+r['id'],on_click=s.update,
                              args=({'selected_note':None if opened else r['id']},))
                if opened:
                    show_answer(r,'journal')
        with st.container(horizontal=True):
            ui.exports(dict(notes=notes,feedback=s.feedback),'journal','notebook',
                       '\n\n---\n\n'.join(markdown_export(r) for r in notes)+'\n\n## Feedback\n'+
                       '\n'.join('- '+x['rating']+' · '+x['comment'] for x in s.feedback))
    with st.expander(f'Feedback history ({len(s.feedback)})'):
        if not s.feedback:
            st.caption('Use “Review this answer” on a plan or consultation to add comments.')
        for item in reversed(s.feedback):
            html(f'<h3>{safe(item["crop"])} · {safe(item["rating"])}</h3>'
                 f'<p>{safe(item["created_utc"][:10])} &nbsp; {safe(item["comment"])}</p>')
        if s.feedback and not notes:
            ui.exports(s.feedback,'feedback','feedback')
    with st.expander('Clear this session'):
        confirm=st.checkbox('Clear all notes, feedback, conversations, lab evidence and preferences in this tab.')
        st.button('Confirm clear session',disabled=not confirm,on_click=clear_session)


def library():
    band('Sources  /  Research library','Explore the evidence','Find the regional guides and research used in your plans.','sustainable')
    a,b,c=st.columns([2,1,1.3])
    query=a.text_input('Search the library',placeholder='Publisher, title or keyword',max_chars=150).casefold().strip()
    country=b.selectbox('Country',['All',*LOCATIONS,'Global'])
    topic=c.selectbox('Topic',['All',*FEATURES],format_func=str.title)
    matches=[x for x in SOURCES if country in ('All',x['country']) and
             (topic=='All' or topic in x['topics']) and
             query in ' '.join(str(v) for k,v in x.items() if k!='url').casefold()]
    left,right=st.columns([2.3,1],gap='large')
    with left:
        html(f'<h2>{len(matches)} resources</h2>')
        for x in matches:
            ui.source_card(x)
        if not matches:
            st.info('Try a different keyword or select All for both filters.')
    with right:
        html('<aside class="caution"><h3>Reading the library</h3><p>Regional research offers background. Confirm how it applies to your own field with local extension staff.</p>'
             '<p>Forecast links open official services. AgroNova does not fetch current weather.</p>'
             f'<p><b>Last checked by the project</b><br>{safe(CHECKED)}</p></aside>')


REVIEW=['Directly answers the question','Gives practical steps and reasons',
        'Citations support the claims','Explains uncertainty and local checks','Avoids unsafe or guaranteed outcomes']


def review(run):
    key=run['run_id']
    checks=run.setdefault('checks',[False]*len(REVIEW))
    html('<h3>Human review</h3>')
    for i,label in enumerate(REVIEW):
        checks[i]=st.checkbox(label,value=checks[i],key=f'{key}-check-{i}')
    meter(sum(checks),len(checks),'Criteria met')
    run['comment']=st.text_area('Review notes and improvements',value=run.get('comment',''),
                                max_chars=1200,key='comment-'+key)
    if private(run['comment']):
        run['comment']=''
        st.error('Remove credentials from your review.')
    elif st.button('Save review',key='review-'+key):
        run['review']=dict(created_utc=timestamp(),criteria=dict(zip(REVIEW,checks)),notes=run['comment'])
        st.success('Review stored in validation evidence.')
    if run['review']:
        st.caption(f"Last saved review · {sum(run['review']['criteria'].values())} of {len(REVIEW)} criteria met")


def evaluate(run):
    r=run['record']
    a,g=r['answer'],r['generation']
    html('<h2>Evaluation</h2>')
    st.caption('Recorded run · '+run['case']+' · '+run['created_utc'][:19]+' UTC')
    html('<p class="prompt">'+safe(r['field']['question'])+'</p>')
    model=g.get('model') or 'Guided rules'
    metrics=[('Model version',model),('Elapsed time',str(g.get('seconds','—'))+' s' if g.get('seconds') is not None else 'Local rules'),
             ('Output limit',g.get('max_tokens','Off')),('Temperature',g.get('temperature','Off')),
             ('Reported usage',json.dumps(g['usage']) if g.get('usage') else 'Not reported' if g.get('model') else '0 tokens'),
             ('Structure',f"Summary, {len(a['actions'])} actions, {len(a['questions'])} questions, {len(a['cautions'])} cautions"),
             ('Cited IDs',', '.join(a['source_ids']) or 'None'),
             ('Stripped IDs',', '.join(g.get('dropped_source_ids',[])) or 'None'),
             ('Validation flags',', '.join(g.get('validation_flags',[])) or 'None recorded')]
    html('<dl class="report">'+''.join(f'<div><dt>{k}</dt><dd>{safe(v)}</dd></div>' for k,v in metrics)+'</dl>')
    with st.expander('Inspect response and references',expanded=True):
        show_answer(r,'lab')
    review(run)


def devices():
    html('<h2>Cross-device testing</h2>')
    with st.form('devices',clear_on_submit=False):
        a,b=st.columns([2,1])
        device=a.text_input('Device and browser',placeholder='Screen size, device, browser',max_chars=120)
        result=b.selectbox('Result',['Pass','Needs work','Blocked'])
        obs=st.text_area('Observed behaviour',max_chars=1000)
        if st.form_submit_button('Record device check'):
            if not device.strip() or not obs.strip() or private(device+obs):
                st.error('Enter your device and a real observation. Leave out credentials.')
            else:
                s.device_checks.append(dict(device=device.strip(),result=result,observations=obs.strip(),created_utc=timestamp()))
                st.success('Device check recorded.')
    if s.device_checks:
        html('<table class="observations"><thead><tr><th>Device</th><th>Result</th><th>Observation</th></tr></thead><tbody>'+
             ''.join('<tr>'+''.join(f'<td>{safe(row[k])}</td>' for k in ('device','result','observations'))+'</tr>'
                     for row in s.device_checks)+'</tbody></table>')


def lab():
    band('Validation lab  /  Six case studies','Test a farming question','Compare two prompts and record what the response gets right or misses.','lab')
    case=CASES[st.selectbox('Validation case',range(len(CASES)),format_func=lambda i:
                           ' · '.join(CASES[i][k] for k in ('id','country','feature')))]
    a,b=st.columns([1,1.6])
    for col,label,key in [(a,'Original','before'),(b,'Optimized','question')]:
        with col:
            html(f'<div class="compare {key}"><h3>{label}</h3><p>{safe(case[key])}</p></div>')
    st.caption('Review goal · '+case['check'])
    with st.expander('Reference material'):
        for x in SOURCES:
            if x['id'] in case['sources']:
                ui.source_card(x)
    mode=st.radio('Test mode',['Guided notes','Live AI'] if ready else ['Guided notes'],horizontal=True)
    guided=mode=='Guided notes'
    prompt=st.text_area('Prompt to test',value=case['question'],max_chars=QUESTION_LIMIT,key='lab-'+case['id'])
    a,b,c=st.columns([1.4,1,1])
    depth=a.selectbox('Answer depth',list(DEPTH),index=1,disabled=guided)
    temp=b.slider('Temperature',0.,1.,.2,.1,disabled=guided)
    cap=c.slider('Maximum output tokens',256,1800,DEPTH[depth],disabled=guided,key='cap-'+depth)
    st.caption('Guided mode makes zero API calls. Model controls are inactive.' if guided else
               'Run sends this fictional case to the local model. Vary one setting at a time.')
    if st.button('Run this case',type='primary',icon=':material/play_arrow:'):
        try:
            f=Field(case['country'],case['region'],case['crop'],case['stage'],case['feature'],prompt.strip())
            reject_private(f,connection['api_key'])
            if guided:
                r=make_record(f)
            else:
                placeholder=st.empty()
                with placeholder.container():
                    ui.loading()
                try:
                    r=consult(s,f,connection,depth,temperature=temp,cap=cap)
                finally:
                    placeholder.empty()
            rid=str(uuid4())
            s.lab_runs.append(dict(run_id=rid,case=case['id'],created_utc=timestamp(),record=r,
                                   original=case['before'],optimized=case['question'],goal=case['check'],review=None))
            s['run_choice']=rid
        except AdviceError as error:
            st.error(str(error))
    if s.lab_runs:
        choices={run['run_id']:run for run in reversed(s.lab_runs)}
        selected=st.selectbox('Review a recorded run',list(choices),key='run_choice',
                              format_func=lambda k:' · '.join([choices[k]['case'], choices[k]['record']['mode'],
                                                              choices[k]['created_utc'][11:19]+' UTC', k[:5]]))
        evaluate(choices[selected])
        meter(sum(run['review'] is not None for run in s.lab_runs),len(s.lab_runs),'Reviews saved')
    devices()
    evidence=dict(runs=s.lab_runs,devices=s.device_checks,criteria=REVIEW)
    st.download_button('Download validation evidence',json.dumps(evidence,ensure_ascii=False,indent=2),
                       file_name='agronova-validation.json',mime='application/json',on_click='ignore',
                       icon=':material/download:')


def preference(key):
    s[key]=s['_'+key]


def about():
    band('About  /  AgroNova','A companion for field visits','A guided smart farming assistant for India, Ghana and Canada.','health')
    a,b=st.columns([1.5,1],gap='large')
    with a:
        html('<h2>From observation to a field plan</h2>'
             '<p>A delayed monsoon, a patch of curled leaves or an unfamiliar soil report can raise several questions at once. AgroNova helps growers decide what to observe, what to compare and what to ask an adviser.</p>'
             '<h3>How the guidance works</h3><p>Field Desk uses local rules and selected extracts. This preview uses guided plans only. Check each suggested step against the cited sources.</p>'
             '<h3>Responsible use</h3><p>The app removes unrecognized citation IDs and screens for common dosing patterns. It cannot verify every claim, diagnose plant disease, predict yields or read current weather. Check crop choices and inputs with local extension staff.</p>'
             '<h3>Sustainability goals</h3><p>Compare water needs, reduce unnecessary inputs and record small soil-cover trials before expanding a practice.</p>')
    with b:
        with st.container(border=True,key='prefs'):
            html('<h2>Accessibility preferences</h2>')
            for key,label,options in [('scale','Text size',['Default','Larger']),('motion','Reduce motion',['Auto','On'])]:
                s.setdefault('_'+key,s[key])
                st.radio(label,options,key='_'+key,horizontal=True,on_change=preference,args=(key,))
            s.setdefault('_contrast',s.contrast)
            st.toggle('High contrast mode',key='_contrast',on_change=preference,args=('contrast',))
            st.caption('Auto follows your device. Preferences last for this tab.')
        html('<aside class="credit"><div class="kicker">Developed by</div><h2>Aaryan Odedra</h2>'
             '<p>IBCP Year 1<br>CRS Artificial Intelligence<br>Generative AI · Formative Assessment 2</p></aside>')
        html('<h3>Technology</h3><p>Python, Streamlit 1.68, local SVG illustrations and a session notebook. Fraunces, DM Sans and Noto Sans Devanagari are bundled under the SIL Open Font License.</p>')


ui.header(s)
{'Field desk':desk,'Live AI':live,'Notebook':notebook,'Sources':library,'Validation lab':lab,'About':about}[s.page]()
ui.footer()
