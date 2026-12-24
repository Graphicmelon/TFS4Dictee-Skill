"""Four-pass dictée. Standard library + ffmpeg. All time values in seconds."""
import array, argparse, base64, ctypes, datetime, hashlib, io, json, os, re
import shutil, subprocess, sys, time, urllib.error, urllib.request, wave, zipfile
from pathlib import Path

CONFIG = Path.home()/'.config/french-dictee/settings.json'
MODELS = {'lite':'gemini-3.8-flash-lite-tts','flash':'gemini-3.8-flash-tts'}
PUNCT = {'.':'point', ',':'virgule', '?':"point d’interrogation", '!':"point d’exclamation",
         ';':'point-virgule', ':':'deux-points', '…':'points de suspension',
         '«':'ouvrez les guillemets','»':'fermez les guillemets',
         '(':'ouvrez la parenthèse',')':'fermez la parenthèse','—':'tiret','–':'tiret',
         '\n':'à la ligne'}
STYLES = {
 'header':'Clearly announce the exercise number in French.',
 'normal':'Read fluently at 88 percent of normal conversational speed. Preserve natural intonation. Never name punctuation.',
 'slow':'Slow careful French dictation at 65 percent speed. Keep each word group connected. Pronounce every written word including punctuation names distinctly. Leave a long silence between groups. Do not add or change any words.'}
BASE = 'Native teacher from Paris, standard French, calm clear voice, precise vowels and natural liaisons. '
RATE = 24000
ENDINGS = ('point','point d’interrogation','point d’exclamation','points de suspension')
MARK = r'<\d+(?:\.\d+)?>'  # <8> means "pause 8 s here"


def check(ok, message):
    if not ok:
        raise SystemExit(message)

def credential(source):
    if source == 'env':
        return os.getenv('GEMINI_API_KEY','').strip()
    check(sys.platform=='darwin','mac requires macOS')
    lib=ctypes.CDLL('/System/Library/Frameworks/Security.framework/Security')
    service,account=b'french-dictee.gemini',b'api-key'
    size,ptr=ctypes.c_uint32(),ctypes.c_void_p()
    status=lib.SecKeychainFindGenericPassword(None,len(service),service,len(account),account,
                                             ctypes.byref(size),ctypes.byref(ptr),None)
    check(not status,f'Keychain status {status}')
    try:
        return ctypes.string_at(ptr,size.value).decode().strip()
    finally:
        lib.SecKeychainItemFreeContent(None,ptr)

def seconds(mark):
    value=float(mark[1:-1])
    check(0<value<=60,f'Pause {mark} must be above 0 and at most 60 seconds')
    return value

def groups(q):
    """Return [text, pause] pairs. A pause of None lets wait() estimate it."""
    text=q['text'].strip()
    check(text and not re.search(r'[<>|]',text),'Empty text or reserved TTS markup')
    parts=[]
    if 'spoken' in q:
        check(isinstance(q['spoken'],list),'spoken must be a list of strings')
        for x in q['spoken']:
            m=re.fullmatch(rf'\s*([^<>|]*[^<>|\s])\s*({MARK})?\s*',x) if isinstance(x,str) else None
            check(m,f'Invalid spoken group {x!r}. Use plain text, optionally ending in a pause such as <8>')
            parts.append([m[1],seconds(m[2]) if m[2] else None])
    else:
        raw=q.get('groups',text)
        def norm(t):
            t=re.sub(r'[ \t]+',' ',t.strip())
            return re.sub(r' ?(\n) ?| (?=[.,;:!?…»)])',r'\1',t)
        check(norm(re.sub(rf'\||{MARK}',' ',raw))==norm(text),'Grouping changed original words or punctuation. Only insert | or a pause such as <8>')
        raw=raw.replace('...','…').replace('“','«').replace('”','»')
        check('"' not in raw,'Use spoken for straight quotes')
        for x in re.split(rf'({MARK}|[|\n;?!…«»()—–]|(?<!\d)[,.:]|[,.:](?!\d))',raw):
            if re.fullmatch(MARK,x):
                check(parts,f'Put {x} after the words it follows')
                parts[-1][1]=seconds(x)
            elif x=='\n' or (x.strip() and x!='|'):
                parts.append([PUNCT.get(x,x.strip()),None])
    check(parts and sum(x=='à la ligne' for x,_ in parts)==text.count('\n'),'Check paragraph cues')
    return parts

def wait(part):
    """Writing time after a group. The estimate only sees length, so the plan can override it."""
    text,pause=part
    if pause is not None:
        return pause
    text=text.replace("'",'’')
    if text=='à la ligne':
        return 3
    if text in ENDINGS:
        return 2
    if text in PUNCT.values():
        return 1.4
    return min(10,max(3,1+len(text)*.22))  # about 1 s to react, then 4-5 letters per second

def plan(questions):
    for i,q in enumerate(questions,1):
        t=q['text'].strip()
        label='Texte' if '\n' in t or re.search(r'[.!?…]\s+\w',t) else 'Phrase'
        header=q.get('header',f'{label} {i}.')
        check(not re.search(r'[<>|]',header),'Invalid header')
        normal=t.splitlines()
        check(all(p.strip() for p in normal),'Use one newline per paragraph break')
        yield header,normal,groups(q)

def payload(model,kind,text):
    part=dict(type='text',text=text,annotations=[dict(type='speech_metadata',style=BASE+STYLES[kind])])
    return dict(model=model,store=False,input=[dict(type='user_input',content=[part])],
                response_format=dict(type='audio'),generation_config=dict(speech_config=[dict(voice='Kore')]))

def request(body,key):
    url='https://generativelanguage.googleapis.com/v1beta/interactions'
    req=urllib.request.Request(url,body,{'Content-Type':'application/json','x-goog-api-key':key})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req,timeout=150) as response:
                return json.load(response)
        except urllib.error.HTTPError as err:
            if err.code!=429 or attempt==3:
                raise SystemExit(f'Gemini HTTP {err.code}. Check access or quota before resuming.')
            wait=re.search(rb'retry in (\d+)s',err.read())
            time.sleep(min(120,int(wait[1])+2) if wait else 65)
        except (OSError,ValueError):
            raise SystemExit('Unknown request outcome. Check usage before resuming.')

def audio_chunks(x):
    if isinstance(x,list):
        for v in x:
            yield from audio_chunks(v)
    elif isinstance(x,dict):
        if isinstance(x.get('data'),str):
            yield base64.b64decode(x['data'])
        for v in x.values():
            yield from audio_chunks(v)

def pcm(raw):
    with wave.open(io.BytesIO(raw)) as w:
        check((w.getframerate(),w.getnchannels(),w.getsampwidth())==(RATE,1,2),'Unexpected WAV format')
        data=w.readframes(w.getnframes())
        check(len(data)>0 and len(data)==2*w.getnframes(),'Incomplete WAV')
        return data

def charge(model,body,result,seconds):
    today=datetime.date.today()
    factor=1 if today.isoformat()<'2027-01-01' else 2
    cost_in,cost_out=.5*factor,(6 if model==MODELS['lite'] else 9)*factor
    u=result.get('usage') or {}
    a,b=u.get('total_input_tokens'),u.get('total_output_tokens')
    estimated=a is None or b is None
    if a is None:
        part=json.loads(body)['input'][0]['content'][0]
        a=round((len(part['text'])+len(part['annotations'][0]['style']))/3.5)
    if b is None:
        b=round(seconds*25)
    return dict(date=str(today),model=model,seconds=seconds,input_tokens=a,output_tokens=b,
                estimated_tokens=estimated,usd_per_million=[cost_in,cost_out],usd=(a*cost_in+b*cost_out)/1e6)

def extend(raw,batch):
    """Extend quiet intervals without cutting into words. Flag ambiguous boundaries."""
    if len(batch)==1:
        return raw
    parts=[x for x,_ in batch]
    samples=array.array('h',raw)
    step=RATE//100
    gaps=[]
    start=None
    for i in range(0,len(samples),step):
        if max(map(abs,samples[i:i+step]))<360:
            if start is None:
                start=i
        else:
            if start is not None and start>0 and i-start>=step*22:
                gaps.append((i-start,(start+i)//2))
            start=None
    count=len(parts)-1
    gaps.sort(reverse=True)
    check(len(gaps)>=count,'Missing pauses. Review cached slow clip and revise groups or regenerate that cached clip.')
    if len(gaps)>count and gaps[count][0]>.8*gaps[count-1][0]:
        print('Review possible ambiguous pauses:',parts)
    cuts=sorted((pos,width) for width,pos in gaps[:count])
    for part,(pos,width) in reversed(list(zip(batch,cuts))):
        samples[pos:pos]=array.array('h',[0])*max(0,round(wait(part)*RATE)-width)
    return samples.tobytes()

def slow_read(parts,clip):
    # Batch text is part of the cache key. Changing how it is built re-bills existing projects.
    batches=[]
    current=[]
    for j,part in enumerate(parts):
        current.append(part)
        if (part[0] in (*ENDINGS,'à la ligne')
            and (j+1==len(parts) or parts[j+1][0] not in PUNCT.values())) or len(current)>=12:
            batches.append(current)
            current=[]
    if current:
        batches.append(current)
    data=[]
    for batch in batches:
        raw=clip('slow',' <long pause> '.join(x for x,_ in batch))
        data.append(extend(raw,batch))
        # The very last group is followed by the gap between readings, so only an explicit pause adds to it.
        pause=batch[-1][1] or 0 if batch is batches[-1] else wait(batch[-1])
        data.append(bytes(round(pause*RATE)*2))
    return b''.join(data)

def render(items,clip,out,cache):
    def pause(t):
        return bytes(round(t*RATE)*2)
    def encode(data,path,metadata=None):
        args=['ffmpeg','-y','-v','error','-f','s16le','-ar',str(RATE),'-ac','1','-i','pipe:0']
        if metadata:
            args+=['-i',str(metadata),'-map_chapters','1','-map_metadata','1']
        subprocess.run(args+['-af','volume=0.85','-b:a','96k',str(path)],input=data,check=True)
    tracks=[]
    meta=[';FFMETADATA1']
    start=0
    for i,(header,paras,parts) in enumerate(items,1):
        h=clip('header',header)
        n=pause(1.2).join(clip('normal',p) for p in paras)
        s=slow_read(parts,clip)
        track=b''.join([pause(.45),h,pause(1.25),n,pause(2.8),s,pause(3.6),s,pause(3.6),n,pause(4)])
        end=start+len(track)/(RATE*2)
        meta.append(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(start*1000)}\nEND={round(end*1000)}\ntitle=Dictée {i}')
        start=round(end,6)
        tracks.append(track)
    index=cache/'chapters.ffmeta'
    index.write_text('\n'.join(meta)+'\n',encoding='utf8')
    encode(b''.join(tracks),out/'dictee.mp3',index)
    with zipfile.ZipFile(out/'tracks.zip','w') as z:
        for i,data in enumerate(tracks,1):
            track=cache/f'{i:02}.mp3'
            encode(data,track)
            z.write(track,track.name)
    return start

def main():
    parser=argparse.ArgumentParser(description='Four-pass French dictation from a JSON plan (Gemini TTS + ffmpeg).')
    parser.add_argument('plan',type=Path,nargs='?',help='JSON plan, see references/production.md')
    parser.add_argument('--out',type=Path,default=Path('outputs'),help='output folder')
    parser.add_argument('--preview',action='store_true',help='print the script and pauses, free, no API call')
    parser.add_argument('--settings',action='store_true',help='show saved model and key source')
    parser.add_argument('--configure',nargs=2,metavar=('MODEL','SOURCE'),help='lite|flash, then env|mac')
    args=parser.parse_args()
    if args.configure:
        model,source=args.configure
        check(model in MODELS and source in ('mac','env'),'Choose lite/flash and mac/env')
        CONFIG.parent.mkdir(parents=True,exist_ok=True)
        CONFIG.write_text(json.dumps(dict(model=model,source=source)),encoding='utf8')
        return
    cfg=json.loads(CONFIG.read_text(encoding='utf8')) if CONFIG.exists() else {}
    if args.settings:
        print(cfg.get('model'),cfg.get('source'))
        return
    check(args.plan,'Provide a plan.json')
    items=list(plan(json.loads(args.plan.read_text(encoding='utf-8-sig'))))
    check(items,'Empty plan')
    if args.preview:
        for h,n,s in items:
            shown=[f'{x[0]} ({wait(x):.1f}s)' for x in s[:-1]]+[s[-1][0]+(f' ({s[-1][1]:.1f}s)' if s[-1][1] else '')]
            print(h,*n,' / '.join(shown),sep='\n')
        return
    check(cfg.get('model') in MODELS and cfg.get('source') in ('env','mac'),'Configure first')
    check(shutil.which('ffmpeg'),'Install ffmpeg')
    model=MODELS[cfg['model']]
    cache=args.plan.parent/(args.plan.stem+'.cache')
    cache.mkdir(exist_ok=True)
    args.out.mkdir(parents=True,exist_ok=True)
    ledger=cache/'usage.jsonl'
    rows=[json.loads(line) for line in ledger.read_text().splitlines()] if ledger.exists() else []
    before=len(rows)
    key=None
    def clip(kind,text):
        nonlocal key
        body=json.dumps(payload(model,kind,text),ensure_ascii=False).encode()
        ident=hashlib.sha256(body).hexdigest()
        path=cache/(ident+'.wav')
        print(kind,ident,flush=True)
        if path.exists():
            return pcm(path.read_bytes())
        if not key:
            key=credential(cfg['source'])
            check(key,'Missing Gemini key')
        result=request(body,key)
        raw=b''.join(audio_chunks(result))
        data=pcm(raw) if raw.startswith(b'RIFF') else b''
        record=charge(model,body,result,len(data)/(2*RATE))
        record.update(clip=ident,kind=kind)
        with ledger.open('a') as file:
            print(json.dumps(record),file=file)
        rows.append(record)
        check(data,'No WAV returned. Check Google usage.')
        temp=path.with_suffix('.tmp')
        temp.write_bytes(raw)
        temp.replace(path)
        return data
    duration=None
    try:
        duration=render(items,clip,args.out,cache)
    finally:
        def totals(batch):
            return dict(requests=len(batch),estimated_token_rows=sum(x['estimated_tokens'] for x in batch),
                        **{k:round(sum(x[k] for x in batch),8) for k in ['seconds','input_tokens','output_tokens','usd']})
        report=dict(estimated_standard_pricing=True,source='https://aistudio.google.com/docs/pricing',
                    duration_seconds=duration,this_run=totals(rows[before:]),project=totals(rows))
        print(json.dumps(report))
        (args.out/'cost.json').write_text(json.dumps(dict(**report,records=rows),indent=2),encoding='utf8')

if __name__=='__main__':
    main()
