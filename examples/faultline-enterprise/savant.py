"""Faultline. A synthetic portfolio, a single Savant request and a local evidence audit."""
import argparse, collections, datetime, getpass, hashlib, json, os, pathlib, random, re, sys, time, urllib.request, urllib.error, webbrowser
MODEL='subq-savant-1.4'
ENDPOINT='https://api.subq.ai/v1/chat/completions'
def read_stream(stream):
    chunks=[];usage={};finish=None;done=False
    for line in stream:
        line=line.decode().strip()
        if not line.startswith('data:'):continue
        item=line[5:].strip()
        if item=='[DONE]':done=True;break
        if not item:continue
        event=json.loads(item)
        if 'error' in event:raise ValueError('API stream returned an error')
        usage=event.get('usage') or usage
        for choice in event.get('choices',[]):
            if finish is not None or choice.get('index',0)!=0:raise ValueError('Unexpected choice')
            delta=choice.get('delta') or {}
            chunks.append(delta.get('content') or '')
            finish=choice.get('finish_reason') or finish
    if finish!='stop' or not done or not any(chunks):
        raise ValueError('Incomplete stream. No score issued.')
    return ''.join(chunks),usage

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

from corpus import SYSTEM

def savant(q):
    if not os.environ.get('SUBQ_API_KEY') and not sys.stdin.isatty():
        raise ValueError('Open a Terminal for hidden entry')
    key=os.environ.get('SUBQ_API_KEY') or getpass.getpass('SubQ key (hidden, never saved): ')
    if not key.strip():raise ValueError('Missing key')
    data=json.dumps(dict(model=MODEL,messages=[dict(role='system',content=SYSTEM),dict(role='user',content=q)],reasoning_effort='high',max_tokens=24000,stream=True)).encode()
    req=urllib.request.Request(ENDPOINT,data=data,headers={'Authorization':'Bearer '+key.strip(),'Content-Type':'application/json'})
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=900) as r:
        if 'application/json' in r.headers.get('Content-Type',''):
            obj=json.load(r);c=obj['choices'][0]
            if c.get('finish_reason')!='stop':raise ValueError('Output truncated')
            return c['message']['content'],obj.get('usage') or {}
        return read_stream(r)

