"""In-memory notes and local inference, isolated to one Streamlit session."""
from copy import deepcopy
from dataclasses import asdict
import json
import re
import time
import unicodedata
from .engine import AdviceError, DEPTH, compact, local_only, make_record

def initialize(s):
    for key,value in dict(notebook=[], feedback=[], lab_runs=[], device_checks=[], turns=[], live_cache={},
                          live_request_count=0, hits=0, tokens=0, token_reports=0, last_call=None,
                          result=None, busy=False, page='Field desk', draft={}, contrast=False,
                          scale='Default', motion='Auto', selected_note=None).items():
        s.setdefault(key,value)


def normalize(item):
    if isinstance(item,str):
        return ' '.join(unicodedata.normalize('NFC',item).casefold().split())
    if isinstance(item,dict):
        return {k:normalize(v) for k,v in item.items()}
    if isinstance(item,list):
        return [normalize(v) for v in item]
    return item


def cache_key(field, depth, history, temperature, cap, connection):
    data=[normalize(asdict(field)),depth,normalize(compact(history)),temperature,cap,
          connection['base_url'],connection['model']]
    return json.dumps(data, ensure_ascii=False,sort_keys=True)


def count_tokens(s, usage):
    if not isinstance(usage,dict):
        return
    total=usage.get('total_tokens')
    if total is None:
        parts=[usage.get(k) for k in ('prompt_tokens','completion_tokens')]
        if all(isinstance(p,int) for p in parts):
            total=sum(parts)
    if isinstance(total,int) and total>=0:
        s['tokens']+=total
        s['token_reports']+=1


def consult(s, field, connection, depth='Balanced', history=(), temperature=.2, cap=None,
            regenerate=False, clock=time.monotonic):
    local_only(**connection)
    field.validate()
    cap=cap if cap is not None else DEPTH[depth]
    key=cache_key(field,depth,history,temperature,cap,connection)
    cache=s['live_cache']
    if not regenerate and key in cache:
        s['hits']+=1
        record=deepcopy(cache[key])
        record['generation'].update(cached=True,live_model_request=False)
        return record
    now=clock()
    if s['busy'] or (s['last_call'] is not None and now-s['last_call'] < 3):
        raise AdviceError('Please wait three seconds between model requests. Your question is still here.')
    s['busy']=True
    s['last_call']=now
    s['live_request_count']+=1
    try:
        record=make_record(field,'Live AI',**connection,depth=depth,history=history,
                           temperature=temperature,max_tokens=cap,observe=lambda u:count_tokens(s,u))
        record['generation']['cached']=False
        if history:
            record['in_reply_to']=history[-1]['id']
        cache[key]=deepcopy(record)
        if len(cache)>40:
            del cache[next(iter(cache))]
        return record
    finally:
        s['busy']=False


def reject_private(field, secret):
    values=json.dumps(asdict(field),ensure_ascii=False)
    if (secret and secret in values) or re.search(r'(?:sk-|AIza)[A-Za-z0-9_-]{18,}',values):
        raise AdviceError('Remove credentials from the field profile or question before continuing.')
