"""screenplay-engine: read a bounded screenplay request. Only explicit project operations may write."""
import contextlib
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import sys
import tempfile

BOOKS = dict(source='source-development', external='external-script', character='character-development',
             story='story-bible', plan='episode-planning', write='script-writing', dialogue='dialogue',
             shootability='shootability', review='roundtable', revision='revision', publish='delivery',
             pipeline='six-stage-pipeline', gates='screenplay-gate-engine')
LIB = Path(__file__).resolve().parents[1] / 'references'


def digest(s):
    return hashlib.sha256(s if isinstance(s, bytes) else s.encode()).hexdigest()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2)


def ensure(test, reason):
    if not test:
        raise ValueError(reason)


def positive(n):
    return type(n) is int and n > 0


def present(s):
    return isinstance(s, str) and bool(s.strip())


def diagnostic(task, field, actual, limit, reason, status='UNKNOWN'):
    return dict(status=status, field=field, actual=actual, limit=limit, reason=reason,
                required_method=task, responsible_owner=task, evidence=field,
                gate_id='SCREENPLAY-' + task.upper(), requirement_source='references/' + BOOKS[task] + '.md')


def section(text, start, end=None):
    ensure(text.count(start) == 1, '找不到唯一段落 ' + start)
    i = text.index(start)
    j = text.index(end, i + len(start)) if end else len(text)
    ensure(text[i:j].partition('\n')[2].strip(), '空段 ' + start)
    return text[i:j]


def book(key):
    p = local(LIB, BOOKS[key] + '.md')
    text = p.read_text(encoding='utf-8')
    ensure(text.strip(), p.name + ' 为空')
    return text


def number(s):
    if s.isdecimal():
        return int(s)
    digits = '零一二三四五六七八九'
    value = 0
    s = s.replace('两','二').replace('〇','零')
    for power, factor in [('千',1000), ('百',100), ('十',10)]:
        if power in s:
            left, s = s.split(power, 1)
            value += factor * digits.index(left.lstrip('零') or '一')
    return value + int(''.join(str(digits.index(c)) for c in s) or '0')


NUM = r'[0-9〇零一二两三四五六七八九十百千]+'
UNIT = re.compile(r'^(?:#+\s*)?(?:第\s*(?:【('+NUM+r')】|('+NUM+r'))\s*集|(EP|SEQ)([0-9]+)(?![0-9]|[-_]SC[0-9]))',re.I)
SCENE_ID = re.compile(r'^(?:#+\s*)?(EP|SEQ)([0-9]+)[-_]SC([0-9]+)',re.I)


def unit_number(s):
    m = UNIT.match(s.strip())
    if m:
        n = number(m[1] or m[2] or m[4])
        return f'SEQ{n:04d}' if m[3] and m[3].upper()=='SEQ' else str(n)


def source_label(value):
    label = str(value)
    match = UNIT.fullmatch(label)
    return unit_number(label) if match else label


def matches_unit(body,key):
    expected=source_label(key)
    for line in body.splitlines():
        scene=SCENE_ID.match(line.strip())
        if scene:
            if not int(scene[3]) or source_label(scene[1]+scene[2])!=expected:
                return False
        elif unit_number(line) not in (None,expected):
            return False
    return True


def read_part(ref, folder, blocks=None):
    ensure(('text' in ref) != ('file' in ref), '指定一份文件或正文')
    raw = (folder / ref['file']).read_bytes() if 'file' in ref else ref['text'].encode()
    key = digest(raw)
    ensure(ref.get('sha256', key) == key, '原件内容已变')
    lines = raw.decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n').split('\n')
    if blocks is not None and 'part' in ref:
        blocks[key]=lines
    first,last = ref.get('lines',[1,len(lines)])
    ensure(positive(first) and positive(last) and first <= last <= len(lines),'行区间无效')
    while first <= last and not lines[first-1].strip():
        first += 1
    while last >= first and not lines[last-1].strip():
        last -= 1
    ensure(first <= last,'正文为空')
    origin = {key:ref[key] for key in ('source_id','name','revision','file','unit','part','parts','use','evidence') if key in ref}
    text = '\n'.join(lines[first-1:last])
    origin.setdefault("name",ref.get("file","正文"))
    origin.update(sha256=key, first=first,last=last,fragment_sha256=digest(text))
    return text,origin,len(raw)


def adopted_sources(q,root,out):
    # Use the effective assignment, including withdrawals and shared scopes.
    key=q['source_for']
    ensure(key=={'character':'角色','story':'故事'}.get(q.get('task'),key),'取用对象不符')
    ensure(not {'sources','idea','expected'}.intersection(q),'不能覆盖工作采用的来源')
    base=local((root/q.get('project','.')).resolve(),'剧本创作')
    view=work_view(base,dict(project_id=q['project_id'],select=[key],purpose='continue'))
    scope=view['scopes'][key]
    ensure(not scope['gaps'] and scope['status'] in ('NOT_STARTED','IN_PROGRESS','LOCKED'),'委托或采用依据待核')
    group,=[g for g in scope['groups'] if 'inactive' not in g]
    if 'assignment' in group:
        group=view['assignments'][group['assignment']]
    def item(name):
        link=group['adopted'][name]
        return link['item'] if 'item' in link else group['selected_inputs'][name]
    ref=item('来源')
    ensure(ref['file']=='来源/材料索引.json' and 'lines' not in ref,'缺完整材料索引')
    index=json.loads(actual(base,ref))
    ensure(index['project']==view['project'] and isinstance(index['scope'],list) and key in index['scope'],'来源项目或范围不符')
    brief,=[r for r in ref['basis'] if r['file']=='来源/材料说明.md' and 'lines' not in r]
    description=actual(base,brief)
    ensure(work_body(description),'材料说明缺正文')
    out.update(brief=description,source_version=ref['version'],source_decision=group['decision'])
    if '创意' in group['adopted']:
        proposal=item('创意')
        out.update(idea=actual(base,proposal),idea_version=proposal['version'])
    if not index['sources']:
        ensure('idea' in out and not index['expected'] and not q.get('select'),'缺获选前提或指定原件')
        return
    expected=list(map(source_label,index['expected']))
    wanted=list(map(source_label,q.get('select',[]))) or expected
    ensure(expected and set(wanted)<=set(expected),'超出来源范围')
    refs=[]
    versions={}
    for row in index['sources']:
        if source_label(row['unit']) in wanted:
            ensure(all(present(row.get(k)) for k in ('source_id','revision','sha256')),'缺原件标识或版本')
            version=(row['revision'],row['sha256'])
            ensure(versions.setdefault(row['source_id'],version)==version,'同一来源存在多个版本')
            refs.append(row)
    materials(dict(sources=refs,expected=wanted),base,out)
    out['coverage']=dict(expected=expected,read=[u['unit'] for u in out['units']])
    out['open_items']=index.get('open_items',[])


def materials(q, root, out):
    if 'source_for' in q:
        out['units']=[]
        adopted_sources(q,root,out)
        return out['units']
    groups,blocks = {},{}
    selected = list(dict.fromkeys(map(source_label,q.get('select',[]))))
    out.update(units=[], scanned_bytes=0, returned_chars=0)
    for i,item in enumerate(q.get('sources',[]),1):
        try:
            text,origin,size = read_part(item,root,blocks)
            out['scanned_bytes'] += size
            lines = text.split('\n')
            marks = [(n,unit_number(l)) for n,l in enumerate(lines) if unit_number(l)]
            if item.get('unit') or not marks:
                label = item.get('unit') or next((unit_number(p) for p in reversed(Path(item.get('file','')).parts) if unit_number(p)),None)
                if not label and Path(item.get("file","")).stem.isdigit(): label=str(int(Path(item["file"]).stem))
                marks = [(0,source_label(label or item.get('name') or f'片段{i}'))]
            for j,(start,label) in enumerate(marks):
                if selected and label not in selected:
                    continue
                end = marks[j+1][0] if j+1<len(marks) else len(lines)
                part = '\n'.join(lines[start:end]).rstrip('\n')
                a = start+origin['first']
                row = dict(origin, first=a,last=a+part.count('\n'),fragment_sha256=digest(part))
                groups.setdefault(label,[]).append((part,row))
        except (ValueError,TypeError,KeyError,OSError,AttributeError) as e:
            out['diagnostics'].append(diagnostic('source',str(item.get('unit',i)),str(item.get('unit',i))+' '+str(item.get("loc",q.get("facts",{}).get(item.get("unit"),{}).get("loc","")))+' '+str(e),'完整来源','回读原件'))
    wanted = selected or list(map(source_label,q.get('expected',[]))) or list(groups)
    if not wanted and not out['diagnostics']:
        raise ValueError('缺少来源')
    for label in wanted:
        try:
            rows = groups.get(label,[])
            ensure(rows,'缺少指定范围')
            total = rows[0][1].get('parts',1)
            chunks, origins = {},[]
            for part,row in sorted(rows,key=lambda v:v[1].get('part',1)):
                n = row.get('part',1)
                ensure(positive(n) and positive(total) and n<=total and total==row.get('parts',1),'分段不一致')
                ensure(chunks.setdefault(n,part)==part,'同一范围存在不同原文')
                for prev in origins:
                    if prev.get('source_id',prev.get('file'))==row.get('source_id',row.get('file')):
                        ensure(prev.get('revision')==row.get('revision'),'原件修订冲突')
                    if prev['sha256']==row['sha256'] and prev.get('part')!=row.get('part'):
                        ensure(prev['last']<row['first'] or row['last']<prev['first'],'分段重叠')
                        ensure(prev['last']<row['first'],'分段顺序错误')
                        if n!=prev.get('part',1)+1:
                            continue
                        gap=blocks[row['sha256']][prev['last']:row['first']-1]
                        ensure(not any(line.strip() for line in gap),'分段之间缺正文')
                origins.append(row)
            ensure(len(chunks)==total,'缺少分段')
            body = '\n'.join(chunks.values())
            out['units'].append(dict(unit=label,text=body,sha256=digest(body),origins=origins))
            out['returned_chars'] += len(body)
        except ValueError as e:
            out['diagnostics'].append(diagnostic('source',label,len(rows),'同版完整片段',str(e)))
    return out['units']


CUSTOM = 'USER_DEFINED'
SMART = 'SMART_RECOMMENDED'
ASK = '请告诉我想制作的总集数，例如：60集'


def choose(q,capacity,question):
    if q.get('format') in ('电影','单篇'):
        return dict(status='SEQUENCE')
    mode = q.get('episode_count_mode')
    prior = q.get('user_requested_episode_count')
    reply = re.sub(r'\s','',q.get('reply',''))
    def wait(prompt, **extra):
        return dict(status='AWAITING_CONFIRMATION',question=prompt,**extra)
    if question and not q.get('capacity_conflict_audit') and '智能推荐集数' not in question and mode!=CUSTOM and question!=ASK:
        return wait(question)
    amounts = re.findall(NUM, reply.replace("一步步来",""))
    if re.match(r'^2[,，]',reply):
        amounts = amounts[1:]
    typing_count = mode==CUSTOM or question==ASK
    new = None
    if reply.startswith("-"): return wait(ASK,episode_count_mode=CUSTOM)
    if reply and (reply.endswith('集') or re.fullmatch(NUM,reply)) and not re.search('第|先写|每批',reply):
        if len(amounts)!=1 or reply.startswith('-'):
            return wait(ASK,episode_count_mode=CUSTOM)
        new = number(amounts[0])
        if not typing_count and reply in ('1','2'):
            new = None
    if new is not None and prior and prior!=new:
        return wait(f'原目标{prior}集，新目标{new}集。请确认采用的总数。',episode_count_mode=CUSTOM)
    target = new if new is not None else prior
    if target is not None and not positive(target):
        return wait(ASK,episode_count_mode=CUSTOM)
    if target is None:
        if typing_count or re.fullmatch(r'(?:选(?:择)?第?)?2项?[,，]?|自定义',reply):
            return wait(ASK if '智能推荐集数' in question else question or ASK,episode_count_mode=CUSTOM)
        if mode!=SMART and reply not in ('1','智能推荐','推荐') and q.get('mode')!='FULL_SCRIPT_PIPELINE':
            return wait(section(book('plan'),'请选择分集方式：','```').strip())
    result = dict(episode_count_mode=CUSTOM if target else SMART,user_requested_episode_count=target)
    if not capacity:
        return dict(result,status='NEED_CAPACITY')
    low,high = capacity['episode_range_min'],capacity['episode_range_max']
    count = target or q.get('exact_episode_count',capacity['recommended_episode_count'])
    ensure(positive(count),'集数应为正整数')
    if low<=count<=high:
        return dict(result,status='READY',exact_episode_count=count)
    ensure(target,'推荐值超出容量')
    audit = q.get('capacity_conflict_audit',{})
    if not all(present(audit.get(k)) for k in ('compression_or_expansion_cost','must_keep_protection','decision')):
        return dict(result,status='CAPACITY_CONFLICT_AUDIT',nearest=max(low,min(high,count)))
    if audit.get('feasible') is not True:
        return dict(result,status='BLOCKED_REPORT',nearest=max(low,min(high,count)))
    scope = q.get('source_scope')
    proposal = digest(encoded([scope,capacity,count,audit]))
    yes = q.get('confirmation',{})
    if scope and yes.get('source')=='user' and yes.get('scope')==scope and yes.get('key')=='CONFIRMED_OVERRIDE' and yes.get('value')==proposal and present(yes.get('evidence')):
        return dict(result,status='CONFIRMED_OVERRIDE',exact_episode_count=count)
    return wait(audit['compression_or_expansion_cost']+'。是否接受此代价？',proposal=proposal,**result)


def assembly(q,out,root):
    task = q['task']
    methods = out['methods'] = {}
    def include(key, start=None,end=None):
        raw = book(key)
        methods[key] = section(raw,start,end) if start else raw
    if (task in ('dialogue','shootability') and q.get('mode')=='外稿'
            or task=='dialogue' and not q.get('mode') and not q.get('sources') and not q.get('facts')):
        include('external')
    include(task)
    if task=='publish' and q.get('resume_work'):
        include('pipeline','## 项目状态与同版恢复','## 阶段①')
        section(methods['pipeline'],'### 恢复时如何裁定停点')
        section(methods['publish'],'## 工作恢复与交回','## 选稿与恢复算法')
    if task=='external':
        if 'assessment' in q:
            unit,=out['units']
            ensure(q['assessment']['revision']==unit['sha256'],'评估与原稿错版')
            assessment=actual(root,q['assessment'])
            ensure(work_body(assessment),'来稿评估缺正文')
            out['assessment']=assessment
        selected=set(map(source_label,q.get('select',[])))
        keys = {x['key'] for x in q.get('decisions',[]) if not selected or x['scope']=='*' or source_label(x['scope']) in selected}
        if 'permission' in keys or q.get('dialogue'):
            include('dialogue')
        elif 'accept' in keys or q.get('protect'):
            include('dialogue','# 对白权限、保护与回签','## 台词与人物表达')
        if q.get('transition'):
            include('plan','### ★ TRANSITION_AS_BEAT','## 四、观众理解')
            methods['transition'] = methods.pop('plan')
        if q.get('timing') or 'duration' in keys or 'duration' in q:
            include('shootability','## 有要求才估时')
    if task in ('write','revision'):
        for key in ('write','dialogue','shootability'):
            include(key)
        if q.get('mode')=='改编' or q.get('adaptation'):
            include('source')
        if task=="revision" and q.get("before"):
            for_revision(q,out,root)
        if task=='write' or 'episode' in q:
            previous(q,out,root)
            if 'before' in out and 'readthrough' in out: ensure([x['text'] for x in out['readthrough']][-len(out['before']):]==list(out['before'].values()),'返修错版')
    if task in ('story','character') and (q.get('pipeline') or 'source_for' in q):
        include('source')
    if task=='story':
        c = section(book('character'),'### ★ WORLD_ANCHOR_CARD','### VISUAL_IDENTITY_SYSTEM')
        ensure('### ★ CHARACTER_ANCHOR_CARD' in c,'缺人物锚')
        out['anchors'] = c
    gate_ids = dict(source='1',character='14',story='124',plan='234',write='12345',review='12345',revision='12345')
    if task in gate_ids:
        prefix,*parts = re.split(r'(?m)(?=^### Gate \d+:)',book('gates'))
        for n in gate_ids[task]:
            ensure(len(parts)>=int(n) and parts[int(n)-1].startswith('### Gate '+n+':') and parts[int(n)-1].partition('\n')[2].split('\n## ')[0].strip(),'Gate '+n+' 缺失')
        out['gates'] = prefix+''.join(parts[int(n)-1] for n in gate_ids[task])
    pending = ''
    if q.get('resume') or q.get('pipeline') or q.get('creative') or task in ('write','revision'):
        ref = q.get('resume',{})
        try:
            if 'resume' in q:
                ensure(all(ref.get(k) for k in ('unit','revision','sha256')),'恢复依据不全')
                pending,origin,_ = read_part(ref,root)
                out['resume'] = dict(unit=ref['unit'],origin=origin,text=pending)
            flow = book('pipeline')
            at = dict(source=0,external=0,character=1,story=2,plan=3,write=4,dialogue=4,shootability=4,review=5,revision=5,publish=5)[task]
            full = q.get('pipeline') and not pending
            titles = ['阶段'+v for i,v in enumerate('①②③④⑤⑥') if full or abs(at-i)<=1]
            titles.extend(['两种制作模式','项目状态与同版恢复','全链禁止越界'])
            if full or q.get('creative') or task in ('write','revision'):
                titles.append('反捧杀原则与创作笔记')
            chunks = re.split('(?m)(?=^## )',flow)
            chosen = []
            for chunk in chunks:
                if chunk.startswith('## ') and chunk.splitlines()[0][3:].split(' ')[0] in titles:
                    ensure(chunk.partition('\n')[2].strip(),chunk.splitlines()[0])
                    chosen.append(chunk)
            for title in titles:
                ensure(sum(c.startswith('## '+title) for c in chosen)==1,'缺少或重复 '+title)
            out['pipeline'] = flow if full else ''.join(chosen)
        except (ValueError,OSError) as e:
            out['diagnostics'].append(diagnostic('pipeline','resume',str(e),[ref.get(k) for k in ('unit','revision','sha256')],'核对阶段交接'))
    if task=='plan' and not out['diagnostics']:
        ctx = out.get('context',{})
        cap = next((v for v in ctx.values() if v['kind']=='capacity'),None)
        if not any(v['kind']=='scene' for v in ctx.values()):
            out['planning'] = choose(q,cap,pending)


def inspect_facts(op,q,out,root):
    facts = q['facts']
    by_kind = lambda kind: {k for k,v in facts.items() if v['kind']==kind}
    events, scenes = by_kind('event'),by_kind('scene')
    task = q['task']
    planning = task in ('plan','write') and (scenes or op!='assemble')
    owner = 'plan' if planning else 'character' if task=='character' else 'story'
    def bad(field,actual,expected,unknown=False):
        out['diagnostics'].append(diagnostic(owner,field,actual,expected,'复核原文位置及同版引用','UNKNOWN' if unknown else 'FAIL'))
    if q.get('partial'):
        bad('partial',True,'完整范围',True)
    if op=='impact':
        prior = q['before']
        keys = set(facts)|set(prior)
        def core(record):
            return {k:v for k,v in record.items() if k!='log'}
        changes = {k for k in keys if core(facts.get(k,{}))!=core(prior.get(k,{}))}
        reached = changes.copy()
        while True:
            more = {k for graph in [prior,facts] for k,v in graph.items() if set(v.get('uses',{}))&reached}-reached
            if not more:
                break
            reached.update(more)
        out.update(changed=sorted(changes),affected=sorted(reached-changes),outside=sorted(keys-reached))
        if gone:=sorted(k for k in set(prior)-set(facts) if prior[k]['kind']=='event'):
            bad('removed',gone,'删除影响审计',True)
    context,identities,primary = {},{},{}
    out.update(identities=identities,primary=primary)
    if op=='assemble':
        out['context']=context
    for k,v in facts.items():
        try:
            ensure(v['loc'] and v['revision'],'缺位置或版本')
            text,o,_ = read_part(v,root)
            context[k]=dict(v,text=text,excerpt=o['fragment_sha256'])
        except (OSError,ValueError,KeyError) as e:
            bad(k,k+' '+str(v.get('loc'))+' '+str(e),'实际内容',True)
    linked=set()
    for k,v in facts.items():
        uses=v.get('uses',{})
        for target,ver in uses.items():
            if target not in facts:
                bad(k+'.uses',target,'引用实物',True)
            elif facts[target]['revision']!=ver:
                bad(k+'.uses.'+target,ver,facts[target]['revision'])
        kind=v['kind']
        for attr,typ in [('actors','character'),('informs','character'),('rules','rule'),('after','event'),('primary','event'),('echo','event')]:
            for key in v.get(attr,[]):
                if key not in facts or facts[key]['kind']!=typ:
                    bad(k+'.'+attr,key,typ,key not in facts)
                elif key not in uses:
                    bad(k+'.uses',key,typ,True)
        if kind=='source' and ('character_id' in v or 'alias' in v or 'quote' in v):
            who,quote,alias=v.get('character_id'),v.get('quote'),v.get('alias')
            if who not in by_kind('character'):
                bad(k+'.character_id',who,'人物',who not in facts)
            elif k not in facts[who].get('uses',{}):
                bad(who+'.uses',k,'别名依据',True)
            elif k in context and facts[who]['uses'][k]==v['revision']:
                count=context[k]['text'].count(quote) if quote else 0
                if count!=1:
                    bad(k+'.quote',quote,'唯一出处',not quote or count>1)
                elif alias and alias not in quote:
                    bad(k+'.alias',alias,quote)
                else:
                    identities.setdefault(who,{})[k]=dict(alias=alias,quote=quote)
        if kind=='capacity':
            linked.update(events&set(uses))
            limits=[v.get(x) for x in ('episode_range_min','recommended_episode_count','episode_range_max')]
            if not all(map(positive,limits)) or limits!=sorted(limits) or v.get('exact_count_locked') is not False:
                bad(k+'.capacity',limits,'未锁定的容量区间',None in limits)
            if not events&set(uses):
                bad(k+'.uses',list(uses),'事件依据',True)
        for key in v.get('after',[]):
            t=facts.get(key,{}).get('time')
            if t is None or v.get('time') is None or t>=v['time']:
                bad(k+'.time',v.get('time'),t,t is None or v.get('time') is None)
        for person,refs in v.get('knows',{}).items():
            for key in refs:
                src=facts.get(key,{})
                if person not in src.get('informs',[]) or key not in uses or src.get('time',0)>=v.get('time',float('inf')):
                    bad(k+'.knows.'+person,key,'先获知','informs' not in src)
        for name,key in v.get('carry',{}).items():
            val=v.get('incoming',{}).get(name)
            expected=facts.get(key,{}).get('outgoing',{}).get(name)
            if val!=expected or val is None or key not in uses:
                bad(k+'.incoming.'+name,val,expected,val is None or expected is None)
        if kind=='scene':
            for event in v.get('primary',[]):
                primary.setdefault(event,[]).append(k)
        if kind=='promise':
            a,b=v.get('seed'),v.get('payoff')
            if not b or not a:
                bad(k+'.payoff',b,'兑现位置')
                continue
            if a not in facts or b not in facts:
                bad(k+'.uses',[a,b],'有效位置',True)
                continue
            first,last=facts[a],facts[b]
            if first['kind']!=last['kind'] or a not in uses or b not in uses:
                bad(k+'.payoff',b,first['kind'])
            elif first.get('show',0)>last.get('show',0) or (a!=b and first.get('show') is not None and first.get('show')==last.get('show')):
                bad(k+'.show',[a,b],'按呈现序回收')
            if 'hook_type' in v:
                close=v['hook_type']=='CLOSURE'
                nxt=facts.get(v.get('next_scene'),{})
                if (v.get('payoff_episode')!=('SELF' if close else last.get('episode')) or
                    not close and (nxt.get('first_action')!=v.get('next_action') or nxt.get('episode')!=first.get('episode',0)+1)
                    or v.get('status','OPEN') not in ('OPEN','PAID','CLOSED')):
                    bad(k+'.hook',b,'兑现集与下一动作')
        if kind=='contract':
            c=facts.get(v['capacity_id'],{})
            target=v['exact_episode_count']
            ensure(positive(target) and (v['episode_count_mode']!=CUSTOM or target==v.get('user_requested_episode_count')),'总数与选择不一致')
            decision=choose(v,c,'')
            if decision.get('exact_episode_count')!=target:
                bad(k+'.capacity',target,decision['status'])
            elif v.get('capacity_conflict_audit',{}).get('conflict_status','WITHIN_RANGE')!='WITHIN_RANGE':
                bad(k+'.conflict_status',target,'WITHIN_RANGE')
            if scenes and {facts[x].get('episode') for x in scenes}!=set(range(1,target+1)):
                bad(k+'.episode',len(scenes),target)
    out['unlinked']=sorted(events-linked)
    if planning:
        for e in sorted(events):
            if len(primary.get(e,[]))!=1 and (facts[e].get('selected',True) or facts[e].get('must_keep')):
                bad(e+'.primary',primary.get(e,[]),'一个主落点')
    reachable=by_kind('source')
    while more:={k for k,v in facts.items() if set(v.get('uses',{}))&reachable}-reachable:
        reachable.update(more)
    for k in sorted(set(facts)-reachable):
        bad(k,k,'可追溯来源',True)



def previous(q,out,root):
    n=q.get('episode',1)
    def full(ref,i):
        part={'diagnostics':[]}
        units=materials(dict(sources=ref['sources'],select=[str(i)]),root,part)
        ensure(len(units)==1 and units[0]['sha256']==ref['sha256'],f'第{i}集全文版本不符')
        ensure(matches_unit(units[0]['text'],str(i)),'集号冲突')
        return units[0]
    if n=='standalone':
        return
    ensure(positive(n),'缺少集号')
    rows=[]
    if n>1:
        out['previous']=full(q['previous'],n-1)
        rows.append(out['previous'])
    if 'batch' not in q:
        return
    batch=q['batch']
    ensure(batch['drafts'],'空批次')
    for i,item in enumerate(batch['drafts'],n):
        rows.append(full(item,i))
    ensure(i<=batch['total'],'超出总集数')
    if i<batch['total']:
        out['next_card']=full(batch['next_card'],i+1)
    if 'continuity' in batch:
        carry={}
        continuity={source_label(k):v for k,v in batch['continuity'].items()}
        ensure(len(continuity)==len(batch['continuity']),'接续表编号重复')
        for row in rows:
            key=row['unit']
            state=json.loads(read_part(continuity[key],root)[0])
            ensure(state['script_sha256']==row['sha256'],'接续表错版')
            for field,v in carry.items():
                actual=state['entry'][field]
                if actual!=v:
                    out['diagnostics'].append(diagnostic('write',f'batch.continuity.{key}.entry.{field}',actual,v,'先承接再跳时','FAIL'))
            carry=state['exit']
    out['readthrough']=rows


def identity(data):
    return digest(encoded(data))


def version_number(version):
    ensure(re.fullmatch(r'v[0-9]{3,}',version),'版本非法')
    n=int(version[1:])
    ensure(n>0 and version==f'v{n:03d}','版本非法')
    return n


def location(key,version):
    version_number(version)
    upstream={'创意':'创意提案','角色':'人物设定','故事':'全剧圣经','分集规划':'分集总表','写作':'写作策略'}
    if key in upstream:
        return f'全剧/{key}/{version}/{upstream[key]}.md'
    ensure(re.fullmatch(r'(EP|SEQ)(?!0000)[0-9]{4}(/方案)?',key),'范围或版本非法')
    folder,name=('方案','分集方案') if '/' in key else ('正文','剧本')
    return f'分集/{key.split("/")[0]}/{folder}/{version}/{name}.md'


def local(base,name):
    path=base/name
    ensure(path.resolve().is_relative_to(base.resolve()) and path.absolute()==path.resolve(),'路径越界或链接重定向')
    return path


def actual(base,ref,files=None):
    path=local(base,ref['file'])
    if files is None:
        source=dict(file=path)
    else:
        if path not in files:
            files[path]=path.read_text(encoding='utf-8-sig')
        source=dict(text=files[path])
    if 'lines' in ref:
        source['lines']=ref['lines']
    body=read_part(source,base)[0]
    ensure(digest(body)==ref['sha256'],'实物已变 '+str(path))
    return body


def selection_reader(base):
    # One validation pass only. Never carry cached input across a commit boundary.
    files,parts={},{}
    def read(ref):
        key=(ref['file'],encoded(ref['lines']) if 'lines' in ref else None,ref['sha256'])
        if key not in parts:
            parts[key]=actual(base,ref,files)
        return parts[key]
    return read


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def grant(base,name,key,items,revision=None):
    p=load_json(local(base,name))
    ensure(p['source']=='user' and not p.get('revoked') and all(present(p[k]) for k in ('evidence','decision_id','decided_at')),'用户决定无效')
    ensure(p['key']==key and p['scope']==sorted(items) and p['revision']==(revision or identity(items)),'决定范围、动作或版本不符')
    return p


def replace_file(path,body):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(body.encode())
    tmp=Path(f.name)
    try:
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)


CAPS=(12,13,10,10,10,12,10,8,8,7)
WEIGHTS=(25,25,17,17,16)
SEATS=('故事主编','商业主编','核心观众','新观众','连看观众')
GATES=('来源权威','故事完整','相邻连续','独立理解','钩子兑现','价值与合规')
REGRESSION=('来源','人物','故事','分集','关键句','场次因果','单集理解','相邻连续','钩子兑现','时间状态','未改场景','审稿问题')


def review_score(r,bodies):
    ensure(type(r['priority']) is bool and type(r['blocking']) is bool and
           all(v in ('通过','失败') for v in r['gates'].values()),'六门或阻断项未评')
    ensure(not r.get('exposure') and not {'grade','total'}.intersection(r),'首读污染或预填结果')
    raw=r.get('score_unit','折算分')=='十分制'
    ensure(raw or r.get('score_unit','折算分')=='折算分','计分单位')
    ensure(set(r['seats'])==set(SEATS) and set(r['gates'])==set(GATES),'五席六门不全')
    ensure(all(x.get('ruling') and x['evidence'] for x in r['disputes']),'分歧未裁')
    scores={}
    opinions=set()
    votes=[]
    total=Decimal(0)
    for i,role in enumerate(SEATS):
        row=r['seats'][role]
        ensure(row['revision']=={k:digest(t) for k,t in bodies.items()} and not row.get('exposure'),'首读版本或隔离无效')
        ensure(present(row['opinion']) and row['opinion'] not in opinions,'缺少独立意见')
        opinions.add(row['opinion'])
        for k,t in bodies.items():
            e=row['evidence'][k]
            ensure(positive(e['line']) and present(e['quote']) and e['quote'] in t.splitlines()[e['line']-1],'引文不符')
        ensure(len(row['scores'])==10 and row.get('panel_weight_percent',WEIGHTS[i])==WEIGHTS[i],'权重不符')
        score=Decimal(0)
        for cap,v in zip(CAPS,row['scores']):
            ensure(type(v) in (float,int) and 0<=v<=(10 if raw else cap),'分数越界')
            score+=Decimal(str(v))*(cap if raw else 10)/10
        ensure(str(row.get('weighted_total',score))==str(score) or Decimal(str(row['weighted_total']))==score,'重复折算')
        scores[role]=score
        total+=score*WEIGHTS[i]/100
        if i>=2:
            ensure(row['watch'] in ('愿看','强烈追看','不愿看','WILL_CONTINUE','MUST_CONTINUE','WILL_DROP'),'追看意愿未评')
            votes.append(row['watch'])
    editors=min(list(scores.values())[:2])
    floor=min(scores.values())
    willing=sum(v in ('愿看','强烈追看','WILL_CONTINUE','MUST_CONTINUE') for v in votes)
    if r['blocking'] or total<70 or set(r['gates'].values())!={'通过'}:
        grade='NOT_READY'
    elif total>=90 and editors>=88 and floor>=80 and willing==3 and sum(v in ('强烈追看','MUST_CONTINUE') for v in votes)>=2 and not r['priority']:
        grade='S'
    elif total>=80 and editors>=78 and floor>=70 and willing>=2:
        grade='A'
    else:
        grade='B'
    return dict(grade=grade,total=str(total),scores={k:str(v) for k,v in scores.items()},independence='NOT_EVALUATED',
                decision='AWAITING_USER_DECISION',selected_action='NONE',allowed_user_actions=['PROCEED_CURRENT','REFINE_OR_REWRITE'],
                risk_acceptance_required=grade in ('B','NOT_READY'))


def round_path(base,r):
    ensure(re.fullmatch(r'B(?!0000)[0-9]{4}/R(?!000)[0-9]{3}',r),'批轮号错误')
    return local(base,'评审/批次/'+r)


def snapshot(base,r,items):
    round_path(base,r)
    keys=sorted(items)
    ensure(keys and all(k[:2]==keys[0][:2] and int(k[-4:])==int(keys[0][-4:])+i for i,k in enumerate(keys)),'送审缺集')
    bodies={}
    for k,row in items.items():
        ensure(re.fullmatch(r'(EP|SEQ)(?!0000)[0-9]{4}',k) and 'lines' not in row,'只审完整单元')
        ensure(row['file'].startswith('来源/') and not row['version'].startswith('v') or row['file']=='草稿/'+location(k,row['version']),'草稿路径错误')
        body=bodies[k]=actual(base,row)
        ensure(not re.search('【创作笔记】|剧情摘要：|上轮总分：',body) and matches_unit(body,k),'送审文字污染')
    return dict(bodies=bodies,revision={k:digest(v) for k,v in bodies.items()},scope_revision=identity([r,items]))


def review_batch(base,r,items,report):
    snap=snapshot(base,r,items)
    ensure(report['scope_revision']==snap['scope_revision'],'审稿轮次错版')
    ref=report['assessment']
    ensure(ref['file']=='评审/批次/'+r+'/审稿意见.md','原评位置错误')
    actual(base,ref)
    return review_score(report,snap['bodies'])


def reviewer(q,out,root):
    base = local((root / q.get('project', '.')).resolve(), '剧本创作')
    r=q['round']
    items = load_json(local(round_path(base, r), '送审清单.json'))
    ensure(sorted(items)==sorted(q['select']),'范围变化')
    snap=snapshot(base,r,items)
    out.clear()
    out.update(diagnostics=[],bodies=snap['bodies'])
    text=book('review')
    if 'seat' in q:
        ensure(not q.get('compare_revision'),'首读禁止比较')
        role=q['seat']
        labels=['### EDITOR-01','### EDITOR-02','### VIEWER-01','### VIEWER-02','### VIEWER-03']
        ensure(all(text.count(x) == 1 for x in labels), '缺席')
        label = labels[SEATS.index(role)]
        brief = re.split(r'(?m)^#{2,3} ', section(text, label)[4:], maxsplit=1)[0]
        title, _, instructions = brief.partition('\n')
        ensure(role in title and instructions.strip(), 'roundtable.md 缺少席位说明 ' + role)
        out.update(seat=role,brief=role+'\n'+brief,instructions='只凭全文首读，按集场引句，独立写下判断、建议和追看意愿。')
    else:
        writing = book('write')
        gates = next((line for line in writing.splitlines() if 'full_series_readthrough' in line), None)
        ensure(gates, 'script-writing.md 缺全剧通读')
        out.update(methods={'review': text}, gates=book('gates'),
                   recheck=section(writing, '### 2.9 METADATA_STRIPPED_READ') + '\n' + gates)
        if q.get('compare_revision'):
            out['regression']=prior_revision(base,r,items)['regression']




def for_revision(q,out,root):
    base = local((root / q.get('project', '.')).resolve(), '剧本创作')
    p=grant(base,q['decision'],'返修',q['before'])
    out.update(before={k:actual(base,v) for k,v in q['before'].items()},protect=p.get('protect',{}))
    if q.get('review_last'):
        out['review_last']=actual(base,p['review'])
    return p


def revise(base,q,out):
    p=for_revision(q,out,base.parent)
    r='/'.join(p['review']['file'].split('/')[2:4])
    folder=round_path(base,r)
    report=load_json(folder/'评分.json')
    ensure(p['review']==report['assessment'],'原评与评分不一致')
    ensure(load_json(folder/'送审清单.json')==q['before'],'原文范围不符')
    review_batch(base,r,q['before'],report)
    ensure(p['value'] in ('重写','精修') and set(q['before'])==set(q['items']),'授权与批次不符')
    bodies=snapshot(base,r,q['items'])['bodies']
    out.update(changes={},constraints={})
    for k,old in out['before'].items():
        new=bodies[k]
        previous_version=q['before'][k]['version']
        prior=0 if q['before'][k]['file'].startswith('来源/') else version_number(previous_version)
        ensure(new!=old and version_number(q['items'][k]['version'])>prior,'须另存新版')
        out['changes'][k]=[digest(old),digest(new)]
        out['constraints'][k]=[]
        for lock in out['protect'].get(k,[]):
            if lock['kind']=='逐字':
                for t in (old,new):
                    ensure(t.count(lock['quote'])==1 and lock['speaker']+'：'+lock['quote'] in t.split(lock['scene'],1)[1],'逐字保护失效')
            else:
                out['constraints'][k].append(lock['constraint'])
        if p['value']=='精修' or 'ranges' in p:
            spans=p['ranges'][k]
            if spans and not isinstance(spans[0],list):
                spans=[spans]
            a,b=old.splitlines(),new.splitlines()
            prev=offset=0
            counts=dict(q.get('line_counts',{}).get(k,{}))
            for start,end in spans+[[len(a)+1,len(a)+1]]:
                ensure(positive(start) and positive(end) and prev<start<=end<=len(a)+1,'窗口错误')
                for i in range(prev,start-1):
                    ensure(i+offset<len(b) and a[i]==b[i+offset],f'{k} 第{i+1}行超出授权')
                if start<=len(a):
                    count=counts.pop(str(start),end-start+1)
                    ensure(positive(count),'替换行数无效')
                    offset+=count-(end-start+1)
                prev=end
            ensure(not counts and len(a)+offset==len(b),'改动行数不符')
    if 'recheck' in q or q.get('apply'):
        audit=q['recheck']
        lines=actual(base,audit).splitlines()
        out['regression']={}
        for field in REGRESSION:
            span=audit['regression'][field]
            ensure(isinstance(span,list) and len(span)==2 and 1<=span[0]<=span[1]<=len(lines),str(span))
            out['regression'][field]='\n'.join(lines[span[0]-1:span[1]])
        for k in bodies:
            actual(base,q['comparisons'][k])
        receipt=local(base,'评审/返修/'+r+'.json')
        record={k:q[k] for k in ('decision','before','items','recheck','comparisons')}
        record['proof_sha']=identity(p)
        if receipt.exists():
            ensure(load_json(receipt)==record,'授权已用')
        elif q.get('apply'):
            replace_file(receipt,encoded(record))


def prior_revision(base,r,items):
    prev=r[:-3]+f'{int(r[-3:])-1:03d}'
    record=load_json(local(base,'评审/返修/'+prev+'.json'))
    ensure(record['items']==items,'复审错版')
    result={}
    revise(base,record,result)
    return result


def selection_snapshot(base, recover=False):
    """Read one generation. A switch interrupted before the mirror update uses the committed index."""
    index = local(base,'定稿/当前.json')
    backup = local(base,'定稿/选择依据.json')
    marker = local(base,'定稿/.待切换.json')

    def checked(path):
        value = load_json(path)
        ensure(value.pop('checksum',None)==identity(value),'索引内容不符 '+path.name)
        return value

    state = dict(items={},pending={},revision=identity([]),receipts={},withdrawals={},versions={})
    from_index = False
    if index.exists():
        try:
            state = checked(index)
            from_index = True
        except (ValueError,TypeError,AttributeError):
            ensure(recover and backup.exists(),'索引损坏，请核对选择依据')
            state = checked(backup)
    elif backup.exists():
        ensure(recover,'请先恢复索引')
        state = checked(backup)
    transition = load_json(marker) if marker.exists() else {}
    if transition:
        ensure(identity(state) in (transition['before'],transition['after']),'中断组合不符')
        if not from_index and state['receipts']:
            ensure(identity(state)==transition['after'],'切换时索引缺失，不能从旧镜像推断已提交版本')
    elif backup.exists() and index.exists():
        try:
            mirror = checked(backup)
        except (ValueError,TypeError,AttributeError):
            ensure(recover,'选择依据损坏，请先恢复')
        else:
            ensure(mirror==state or state['revision']==identity([mirror['revision'],state['last']]),
                   '当前索引与选择依据冲突')
    return state, transition if transition.get('after')==identity(state) else {}


def adopt_selection(base,data,state,proof):
    """A user may explicitly adopt selected keys in an existing commission."""
    ensure(identity(data)==proof['expected_work'],'工作依据旧修订冲突')
    token = identity(proof)
    permissions = {}
    ensure(proof['adopt'] and set(proof['adopt'])<=set(proof['scope']),'工作采用范围不符')
    for key,decision in proof['adopt'].items():
        matches = [g for g in data['groups'] if g['decision']==decision]
        ensure(len(matches)==1 and state['items'][key]['receipt']==token,'工作委托或选择不符')
        group = matches[0]
        scope = group['scope']
        contract = dict(project=data['project'],scope=scope,mode=group['mode'])
        if decision not in permissions:
            permissions[decision] = grant(base,decision,'委托',scope,identity(contract))
        permission = permissions[decision]
        ensure(present(permission['value']) and group['mode'] in ('STEPWISE','FULL_SCRIPT_PIPELINE'),'委托不明')
        ensure(key in scope and key not in group.get('changes',{}),'工作范围无效')
        group.setdefault('adopted',{})[key] = dict(receipt=token)
    return data


def switched_work(base,state,transition,data):
    if 'work' not in transition or identity(data)==transition['work']:
        return data
    proof = load_json(local(base,state['receipts'][state['last']]))
    ensure(identity(proof)==state['last'],'共同决定已变')
    result = adopt_selection(base,data,state,proof)
    ensure(identity(result)==transition['work'],'共同提交的工作组合已变')
    return result


def write_index(base,state,out,before=None,work=None):
    folder=local(base,'定稿')
    marker=local(folder,'.待切换.json')
    value=encoded(dict(state,checksum=identity(state)))
    if before is not None:
        change=dict(before=before,after=identity(state))
        if work is not None:
            change['work']=identity(work)
        replace_file(marker,encoded(change))
    # The atomic rename of 当前.json is the only commit point.
    replace_file(local(folder,'当前.json'),value)
    replace_file(local(folder,'选择依据.json'),value)
    if work is not None:
        replace_file(local(base,'工作依据.json'),encoded(work))
    marker.unlink(missing_ok=True)
    lines=['# 当前选稿']
    for key,row in state['items'].items():
        note='回查 '+'、'.join(state['pending'][key]) if key in state['pending'] else row['file']
        lines.append(f"- {key} {row['version']} {note}")
    try:
        replace_file(local(folder,'查阅.md'),'\n'.join(lines))
    except (ValueError,OSError):
        out['stale_views']=['定稿/查阅.md']


def analyze(old,patch,out):
    merged={k:v for k,v in {**old,**patch}.items() if v}
    pending={}
    seen=set()
    def conflict(k,reason):
        out['diagnostics'].append(diagnostic('publish',k,reason,'同组、同版、接续一致','核对受影响单元','FAIL'))
    def visit(k,path):
        ensure(k not in path,'循环引用')
        if k in seen:
            return
        row=merged[k]
        for parent,sha in sorted(row.get('uses',{}).items()):
            if parent in merged:
                visit(parent,path|{k})
            if parent in pending or merged.get(parent,{}).get('sha256')!=sha:
                pending.setdefault(k,[]).append(parent)
                if k in patch:
                    conflict(k,parent)
                    out['diagnostics'].append(diagnostic('publish',k,parent,sha,'找不到指定版本'))
        seen.add(k)
    for k,row in merged.items():
        visit(k,set())
        requires=row.get('requires',{})
        if set(old.get(k,{}).get('requires',{}))-set(requires) and not (row.get('release') and row['release'] in row['basis']):
            conflict(k,'交接遗漏')
        for parent,values in requires.items():
            for name,v in values.items():
                if merged.get(parent,{}).get('provides',{}).get(name)!=v:
                    conflict(k,[parent,name])
    for rows in (old,merged):
        for k,row in rows.items():
            for mate in row.get('joint',[]):
                if (k in patch)!=(mate in patch):
                    conflict(k,mate)
    changes={k:{field:dict(before=old.get(k,{}).get(field),after=(v or {}).get(field)) for field in ('version','sha256')} for k,v in patch.items()}
    out.update(changes=changes,pending=pending,unaffected=sorted(set(merged)-set(pending)-set(patch)))
    return merged


def verify_plan(read,row,plan,items):
    for field,key in (('ip_version','角色'),('story_version','故事')):
        if field not in plan:
            continue
        version=plan[field]
        path=location(key,version)
        if key in row.get('uses',{}):
            parent=items.get(key,{})
            ensure(parent.get('version')==version and parent.get('sha256')==row['uses'][key],key+' 上游绑定错版')
        else:
            refs=[part for part in row['basis'] if part['file'] in ('草稿/'+path,'定稿/'+path)]
            ensure(len(refs)==1 and 'lines' not in refs[0],key+' 缺同版上游绑定 '+version)

    ensure(plan.get('version')==row['version'],'事件分配与总表错版')
    ensure({'planning_contract','episode_ids','files'}<=plan.keys(),'事件分配缺规划约定、单元范围或详卡绑定')
    contract=plan['planning_contract']
    count=contract['exact_episode_count']
    if contract.get('user_requested_episode_count') is not None:
        ensure(contract['user_requested_episode_count']==count,'分集规划与用户指定范围不符')
    ids=plan['episode_ids']
    ensure(positive(count) and isinstance(ids,list) and len(ids)==count,'分集规划单元数与约定不符')
    prefix='SEQ' if ids[0].startswith('SEQ') else 'EP'
    expected=[f'{prefix}{i:04d}' for i in range(1,count+1)]
    ensure(ids==expected,'分集规划编号重复、缺漏或错序 '+str(sorted(set(expected)^set(ids))))
    cards=plan['files']
    ensure(isinstance(cards,dict),'分集规划缺逐卡引用')
    ensure(set(cards)==set(ids),'详卡未绑定或越界 '+str(sorted(set(ids)^set(cards))))
    for unit in ids:
        card=cards[unit]
        ensure(isinstance(card,dict) and {'file','sha256','version'}<=card.keys(),unit+' 详卡引用不完整')
        path=location(unit+'/方案',card['version'])
        ensure(card['file'] in ('草稿/'+path,'定稿/'+path) and 'lines' not in card,unit+' 详卡错位或错版')
        ensure(work_body(read(card)),unit+' 详卡缺正文')


def verify_item(base,k,row,proof,read,items,*,publishing=False,continuing=False):
    body=read(row)
    route=row['route']
    basis=row.get('basis',[])
    if route!='原件':
        # Old standalone approvals bind the text only. They never authorize a handoff.
        standalone=('expected' not in proof and k not in proof.get('adopt',{})
                    and not row.get('uses') and not row.get('requires')
                    and (k=='角色' or route in ('送审','润色'))
                    and all(part['file'].startswith('来源/') for part in basis))
        if publishing and route in ('润色','送审') and not standalone:
            for part in basis:
                path=Path(part['file'])
                if path.name in ('审读依据.md','连续性.json'):
                    ensure(path.parent==Path(row['file']).parent,k+' 正文依据错版 '+path.name)
        if continuing or (publishing and not standalone):
            gaps=list(work_gaps(read,k,row,body,True))
            ensure(not gaps,'、'.join(gaps))
        ensure(basis,'缺选稿依据 '+k)
    for ref in basis:
        read(ref)
    if k=='分集规划' and route=='上游':
        for ref in basis:
            if Path(ref['file']).name=='事件分配.json':
                if publishing:
                    ensure(Path(ref['file']).parent==Path(row['file']).parent,'事件分配未绑定到总表所在版本')
                plan=json.loads(read(ref))
                # Previously selected collections can carry embedded cards without a separate file map.
                if publishing or continuing or 'files' in plan:
                    verify_plan(read,row,plan,items)
    path=selection_path(k,row)
    if k.startswith(('EP','SEQ')) and '/' not in k:
        ensure(matches_unit(body,k),'正文集号不符')
    if route=='原件':
        ensure(local(base,row['file']).is_relative_to(base/'来源'),'原件路径错误')
    else:
        ensure(row['file'] in ('草稿/'+path,'定稿/'+path),'版本路径不符')
        if route=='送审':
            manifest=json.loads(read(row['manifest']))
            report=json.loads(read(row['review']))
            r='/'.join(row['review']['file'].split('/')[2:4])
            ensure(row['manifest']['file']==f'评审/批次/{r}/送审清单.json' and manifest[k]['sha256']==digest(body) and manifest[k]['version']==row['version'],'送审错版')
            score=review_batch(base,r,manifest,report)
            row['grade']=score['grade']
            if report['mode']!='独立':
                read(row['exception'])
                ex=grant(base,row['exception']['file'],'降级替代',manifest,report['scope_revision'])
                ensure(report['mode']=='模拟预审' and ex['value']=='允许模拟预审','模拟需另行授权')
            if score['risk_acceptance_required']:
                ensure(proof['value']=='接受风险' and proof['grades'][k]==row['grade'] and present(proof['risk']),'风险未接受')
        elif route=='润色':
            auth=json.loads(read(row['authorization']))
            ensure(auth['select']==[str(int(k[-4:]))],'回签范围错误')
            check={'diagnostics':[]}
            for src in auth['sources']:
                local(base,src['file'])
            materials(auth,base,check)
            check_page(dict(auth,task='external',candidate=dict(text=body)),check,base)
            ensure(check['signed'] and not check['diagnostics'],'回签无效')
        else:
            ensure(route=='上游' and (k.endswith('/方案') or path.startswith('全剧/')),'选稿类型错误')
    return body


def export_bundle(base,q,out,state,bodies):
    p=grant(base,q['decision'],'导出',bodies,out['export_revision'])
    ensure(p['value']=='允许' and all(state['items'][k].get('exportable') and re.fullmatch(r'(EP|SEQ)(?!0000)[0-9]{4}',k) for k in bodies),'未获导出许可')
    for field in ('combine','creative_basis'):
        ensure(p.get(field,False)==q.get(field,False),'导出范围不符')
    ensure(re.fullmatch(r'F(?!0000)[0-9]{4}',q['bundle']),'交付编号无效')
    dest=local(base,'交付/'+q['bundle'])
    ensure(not dest.exists(),'禁止覆盖交付')
    files={k+'.md':t for k,t in bodies.items()}
    files['剧本目录.md']='# 剧本目录\n\n'+'\n'.join(f'- [{k}]({k}.md)' for k in bodies)
    if q.get('combine'):
        files['合集.md']='\n\n'.join(bodies.values())
    if q.get('creative_basis'):
        lines=[]
        for key in ('世界时代与禁区','关系变化及称呼','人物驱动与表演'):
            lines.append('## '+key)
            ensure(p['notes'][key],'空附页')
            for note in p['notes'][key]:
                k=note['unit']
                row=state['items'][k]
                ensure(note['scene'] in bodies[k].splitlines() and present(note['quote']) and any(ref['sha256']==note['source'] and note['quote'] in actual(base,ref) for ref in row['basis']),'引句无依据')
                lines.append(f"{k} · {row['version']} · {note['scene']}　「{note['quote']}」{note['text']}")
        files['创作依据.md']='\n\n'.join(lines)
    out['manifest']=dict(items={k:{f:state['items'][k][f] for f in ('sha256','version')} for k in bodies},files={k:digest(t) for k,t in files.items()},restrictions=p.get('restrictions',[]),risks=p.get('risks',[]))
    files['内容清单.json']=encoded(out['manifest'])
    ensure(not re.search(r'评审/|草稿/|来源/|decision_id|'+re.escape(str(base.parent)),encoded(files)),'含内部资料')
    if q.get('apply'):
        dest.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            stage=Path(tmp)/'交付'
            for name,text in files.items():
                replace_file(stage/name,text)
                ensure((stage/name).read_bytes()==text.encode(),'写入不完整')
            stage.rename(dest)




@contextlib.contextmanager
def writer(base,apply):
    if not apply:
        yield
        return
    if os.name=='posix':
        import fcntl
        fd=os.open(base,os.O_RDONLY)
        try:
            fcntl.flock(fd,fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield
        finally:
            os.close(fd)
        return
    lock=base/'.写入中'
    lock.mkdir()
    try:
        yield
    finally:
        lock.rmdir()


WORK_ERRORS = (ValueError, KeyError, OSError, TypeError, AttributeError, IndexError)


def work_inventory(base, wanted):
    # Directory entries locate candidates but never appoint a version.
    drafts, rounds, gaps = {}, {}, []
    for pattern in ('全剧/*/*/*.md', '分集/*/*/*/*.md'):
        for path in sorted(local(base,'草稿').glob(pattern)):
            parts = path.relative_to(base/'草稿').parts
            key = parts[1] + ('/方案' if parts[2]=='方案' else '')
            if wanted and key not in wanted:
                continue
            try:
                name = '草稿/'+location(key,parts[-2])
                if name==str(path.relative_to(base).as_posix()) and local(base,name).is_file():
                    drafts.setdefault(key,[]).append(dict(file=name,version=parts[-2]))
            except WORK_ERRORS as error:
                gaps.append(f'{key} 候选待核 {error}')
    for path in sorted(local(base,'评审/批次').glob('*/*')):
        r = '/'.join(path.parts[-2:])
        try:
            manifest = round_path(base,r)/'送审清单.json'
            items = load_json(local(base,manifest))
            if wanted and isinstance(items,dict) and items and not wanted.intersection(items):
                continue
            snap = snapshot(base,r,items)
            rounds[r] = dict(scope=sorted(items), revision=snap['scope_revision'],
                             file=str(manifest.relative_to(base)))
        except WORK_ERRORS as error:
            gaps.append(f'评审/批次/{r} 轮次待核 {error}')
    return drafts, rounds, gaps


def work_choices(base, wanted, gaps, state):
    choices, withdrawn, issues, texts = {}, {}, {}, {}
    try:
        keys = set(state['items']) | set(state['withdrawals'])
        if wanted:
            keys &= wanted
        try:
            texts = verify_group(base,state,keys.intersection(state['items']))
        except WORK_ERRORS:
            # A damaged dependency must not hide unrelated, independently readable choices.
            texts = {}
        for key in sorted(keys):
            try:
                row = state['items'].get(key)
                if row:
                    if key not in texts:
                        texts.update(verify_group(base,state,[key]))
                    choices[key] = dict(row,decision=state['receipts'][row['receipt']])
                else:
                    token = state['withdrawals'][key]
                    name = state['receipts'][token]
                    proof = load_json(local(base,name))
                    ensure(identity(proof)==token and key in proof['scope'],'决定已变')
                    ensure(proof['value']=='撤回','撤回依据不符')
                    withdrawn[key] = dict(decision=name,sha256=proof['previous'][key])
            except WORK_ERRORS as error:
                issues[key] = f'选稿待核 {error}'
    except WORK_ERRORS as error:
        gaps.append(f'定稿待核 {error}')
    return choices, withdrawn, issues, texts


def work_ref(read,key,ref):
    ensure(not Path(ref['file']).is_absolute(),'工作引用须为项目相对路径')
    if ref['file'].startswith('来源/'):
        ensure(present(ref['version']),'缺来源修订')
    else:
        ensure(ref['file']=='草稿/'+location(key,ref['version']),'工作对象或版本错位')
    text = read(ref)
    if re.fullmatch(r'(EP|SEQ)\d{4}',key):
        ensure(matches_unit(text,key),'正文集号不符')
    for part in ref.get('basis',[]):
        read(part)
    return text


def work_body(text):
    return any(line.strip() and not re.match(r'^\s*#{1,6}(?:\s|$)',line) for line in text.splitlines())


def work_gaps(read,key,ref,body,continuing):
    # Check only material needed here. A chosen text remains independently readable.
    if not work_body(body):
        yield key+' 缺可复读正文 '+ref['file']
    required = {'角色':('人物索引.json',), '故事':('改编与容量.md','因果依据.json'),
                '分集规划':('事件分配.json',)}.get(key,())
    if continuing and re.fullmatch(r'(EP|SEQ)\d{4}',key):
        required = ('审读依据.md','连续性.json')
    for name in required:
        matches = [part for part in ref.get('basis',[]) if Path(part['file']).name==name]
        if len(matches)!=1:
            yield key+' 缺唯一同版依据 '+name
            continue
        path = Path(matches[0]['file'])
        if path.parts[0] in ('定稿','草稿') and path.parent.parts[1:]!=Path(ref['file']).parent.parts[1:]:
            yield key+' 依据错版 '+name
            continue
        content = read(matches[0])
        if path.suffix=='.json':
            try:
                data = json.loads(content)
            except ValueError:
                yield key+' 无法解析 '+name
                continue
            if not isinstance(data,(dict,list)) or not data:
                yield key+' 缺实际内容 '+name
        elif not work_body(content):
            yield key+' 缺可复读正文 '+name


def work_inputs(base,group,choices,chosen_text,read,continuing):
    adopted = group.get('adopted',{})
    gaps = []
    full = group['mode']=='FULL_SCRIPT_PIPELINE'
    for key,link in adopted.items():
        if 'receipt' in link:
            ensure(key in choices and choices[key]['receipt']==link['receipt'],'采用的正式选择已失效 '+key)
            ref = choices[key]
            if ref['route']!='原件':
                gaps.extend(work_gaps(read,key,ref,chosen_text[key],continuing or full))
            continue
        ref = link['item']
        body = work_ref(read,key,ref)
        if full:
            check = json.loads(read(link['check']))
            ensure(check['revision']==identity(ref) and check['result']=='PASS','同版专业校验未通过 '+key)
        else:
            proof = grant(base,link['decision'],'采用',{key:ref})
            ensure(proof['value']=='确认','未确认采用 '+key)
        if not ref['file'].startswith('来源/'):
            gaps.extend(work_gaps(read,key,ref,body,continuing or full))
            if full and not ref.get('basis') and not (present(check.get('evidence')) and check['evidence'] in body):
                gaps.append(key+' 缺同版专业依据')
        for upstream,revision in ref.get('uses',{}).items():
            ensure(upstream in adopted and identity(adopted[upstream])==revision,'上游已变 '+upstream)
    return adopted,gaps


def work_point(read,key,point,adopted,rounds):
    target = point.get('target')
    if target:
        if 'file' in target:
            body = work_ref(read,key,target)
            if 'position' in point:
                pos = point['position']
                scene = pos['scene']
                ensure(re.fullmatch(re.escape(key)+r'-SC[0-9]{2,}',scene) and body.count(scene)==1,'场号待核')
                part = re.split(r'(?m)^(?:EP|SEQ)\d+-SC\d+',body.split(scene,1)[1],1)[0]
                ensure(present(pos['last']) and part.count(pos['last'])==1 and present(pos['remaining']),
                       '断点与正文不符')
        else:
            version_number(target['version'])
            ensure('position' not in point,'缺断点正文')
    else:
        ensure('position' not in point,'缺在办对象')
    for name,revision in (target or {}).get('uses',{}).items():
        ensure(name in adopted and identity(adopted[name])==revision,'在办上游已变 '+name)
    if 'batch' in point:
        batch = point['batch']
        ensure(re.fullmatch(r'B(?!0000)\d{4}',batch['id']) and batch['first']<=key<=batch['last']
               and batch['first'][:-4]==key[:-4]==batch['last'][:-4],'批次边界不符')
    if 'round' in point:
        r = point['round']
        ensure(r in rounds and key in rounds[r]['scope'] and rounds[r]['revision']==point['revision']
               and r.split('/')[0]==point['batch']['id'],'轮次待核 '+r)
    question = point.get('question')
    if question:
        if 'file' in question:
            question = json.loads(read(question))
        subject = {k:v for k,v in point.items() if k!='question'}
        ensure(question['revision']==identity([key,adopted,subject]) and present(question['text'])
               and question['kind'] in ('确认','取舍'),'原题已失效')
        if 'options' in question:
            ensure(isinstance(question['options'],dict),'选项须逐项定位')
        if question['kind']=='确认':
            ensure(target and 'file' in target,'缺待确认成果')
        else:
            ensure(question['options'] and all(present(v) for v in question['options'].values()),'缺原选项')
        return ('AWAITING_CONFIRMATION' if question['kind']=='确认' else 'AWAITING_USER_DECISION'),question
    if (target and 'file' in target) or 'round' in point:
        return 'IN_PROGRESS',None
    return ('LOCKED' if key in adopted and not target else 'NOT_STARTED'),None


def work_error(row,error):
    row.update(status='BLOCKED' if isinstance(error,(OSError,KeyError,TypeError,AttributeError)) else 'STALE',
               gap=str(error))


def work_view(base,q):
    selected = q.get('select',[])
    ensure(isinstance(selected,list) and all(present(k) for k in selected),'范围须为对象列表')
    wanted = set(selected)
    work = local(base,'工作依据.json')
    data = load_json(work) if work.exists() else {}
    project = data.get('project')
    if work.exists():
        ensure(present(project) and isinstance(data['groups'],list),'工作依据缺项目或委托')
    ensure('project_id' not in q or project==q['project_id'],'项目标识不符')
    drafts, rounds, gaps = work_inventory(base,wanted)
    try:
        state,transition = selection_snapshot(base,recover=True)
    except WORK_ERRORS as error:
        gaps.append(f'定稿待核 {error}')
        state,transition = dict(items={},withdrawals={}),{}
    ensure(data==(load_json(work) if work.exists() else {}),'工作依据在读取时切换，请重读')
    data = switched_work(base,state,transition,data)
    groups = [g for g in data.get('groups',[]) if not wanted or wanted.intersection(g['scope'])]
    needed = wanted.union(*(g.get('adopted',{}) for g in groups)) if wanted else set()
    choices, withdrawn, issues, chosen_text = work_choices(base,needed,gaps,state)
    # Share only verified content for this read. Permissions and decisions stay local to each assignment.
    texts = {}
    def read(ref):
        locator = (ref['file'],encoded(ref['lines']) if 'lines' in ref else None,ref['sha256'])
        if locator not in texts:
            texts[locator] = actual(base,ref)
        return texts[locator]

    scopes,assignments = {},[]
    for group in groups:
        scope = group['scope']
        ensure(scope and len(set(scope))==len(scope),'委托范围为空或重复')
        common = dict(decision=group.get('decision'),mode=group.get('mode'),scope=scope)
        rows = {key: (dict(assignment=len(assignments)) if len(scope)>1 else common)
                for key in scope if not wanted or key in wanted}
        if len(scope)>1:
            assignments.append(common)
        for key,row in rows.items():
            scopes.setdefault(key,[]).append(row)
        try:
            contract = dict(project=project,scope=scope,mode=group['mode'])
            proof = grant(base,group['decision'],'委托',scope,identity(contract))
            ensure(present(proof['value']) and group['mode'] in ('STEPWISE','FULL_SCRIPT_PIPELINE'),'委托不明')
            common.update(permission=proof['value'],decision_revision=identity(proof))
            for key,row in rows.items():
                if key not in group.get('changes',{}):
                    continue
                try:
                    change = group['changes'][key]
                    decision = grant(base,change,'变更',[key],identity([key,common['decision_revision']]))
                    ensure(decision['value'] in ('替代','撤回','暂止'),'范围变更不明')
                    row.update(change=change,inactive=decision['value'])
                except WORK_ERRORS as error:
                    work_error(row,error)
            active = {k:v for k,v in rows.items() if 'inactive' not in v and 'gap' not in v}
            if not active:
                continue
            adopted,missing = work_inputs(base,group,choices,chosen_text,read,q.get('purpose')=='continue')
            if missing:
                common['input_gaps'] = missing
            common.update(adopted=adopted,selected_inputs={k:choices[k] for k,v in adopted.items() if 'receipt' in v})
        except WORK_ERRORS as error:
            for row in rows.values():
                if 'inactive' not in row and 'gap' not in row:
                    work_error(row,error)
            continue
        for key,row in active.items():
            try:
                point = group.get('current',{}).get(key,{})
                status,question = work_point(read,key,point,adopted,rounds)
                row.update(current={k:v for k,v in point.items() if k!='question'},status=status,question=question)
                if missing:
                    row['gap'] = '、'.join(missing)
                    if not question:
                        row['status'] = 'BLOCKED'
            except WORK_ERRORS as error:
                work_error(row,error)

    actions = dict(NOT_STARTED='核对首个必要前提',IN_PROGRESS='复读在办实物，核对未完范围',
                   AWAITING_CONFIRMATION='交回同版成果和原题',AWAITING_USER_DECISION='交回原题和选项',
                   LOCKED='按获准用途读取',STALE='回源复验变更',BLOCKED='补核缺口')
    results = {}
    for key in sorted(wanted or set(scopes)|set(drafts)|set(choices)|set(withdrawn)|set(issues)|
                      {k for r in rounds.values() for k in r['scope']}):
        rows = scopes.get(key,[])
        live = [row for row in rows if 'inactive' not in row]
        missing = [issues[key]] if key in issues else []
        if len(live)>1:
            status = 'BLOCKED'
            missing.append(f'{key} 委托重叠，本次按哪一项委托继续？')
        elif live:
            status = live[0]['status']
            if status=='NOT_STARTED' and key in drafts and not live[0]['current'].get('target'):
                status = 'BLOCKED'
                missing.append('已有候选，缺在办目标或采用依据')
            if 'gap' in live[0]:
                missing.append(live[0]['gap'])
        else:
            status = 'BLOCKED'
            missing.append('缺有效工作委托，仅查阅可证材料')
        forbidden = ['代答或自动选稿','未经授权交付']
        if status not in ('NOT_STARTED','IN_PROGRESS','LOCKED'):
            forbidden.append('继续写作')
        if key not in choices:
            forbidden.append('按正式稿取用')
        stage = {'来源':'①','创意':'①','角色':'②','故事':'③','分集规划':'④','写作':'⑤'}.get(
            key,'④' if key.endswith('/方案') else '⑤')
        if any('round' in row.get('current',{}) for row in live):
            stage = '⑥'
        results[key] = dict(stage=stage,status=status,groups=rows,candidates=drafts.get(key,[]),chosen=choices.get(key),
                            withdrawal=withdrawn.get(key),gaps=missing,allowed=actions[status],forbidden=forbidden)
    if not results:
        gaps.append('缺工作委托与可定位对象，请核项目与受托范围')
    view = dict(project=project,expected=identity(data),assignments=assignments,scopes=results,rounds=rounds,gaps=gaps)
    return dict(view,revision=identity(view),progress=work_progress(view))


def work_progress(view):
    lines = ['# 创作进度', '', '项目 '+(view['project'] or '待核'), *view['gaps']]
    def describe(group):
        lines.append(f"- 委托 [{group['mode']}](<{group['decision']}>) "+group.get('inactive',''))
        for name,link in group.get('adopted',{}).items():
            ref = group['selected_inputs'].get(name) or link['item']
            label = '待核工作采用' if group.get('input_gaps') else '工作采用'
            lines.append(f"- {label} {name} [{ref['version']}](<{ref['file']}>)")
        if 'permission' in group:
            lines.append('- 受托条件 '+group['permission'])
    for number,group in enumerate(view['assignments'],1):
        lines.extend(['',f"## 委托 {number}"])
        describe(group)
    for key,item in view['scopes'].items():
        lines.extend(['',f"## {key} · 阶段{item['stage']} · {item['status']}",item['allowed'],*item['gaps'],
                      '禁止 '+'、'.join(item['forbidden'])])
        for group in item['groups']:
            if 'assignment' in group:
                lines.append(f"- 委托 {group['assignment']+1} "+group.get('inactive',''))
            else:
                describe(group)
            if group.get('change'):
                lines.append(f"- [变更依据](<{group['change']}>)")
            point = group.get('current',{})
            if 'batch' in point:
                batch = point['batch']
                lines.append(f"- {point.get('round',batch['id'])} · {batch['first']} 至 {batch['last']}")
            if 'target' in point:
                target = point['target']
                lines.append('- 在办 '+(f"[{target['version']}](<{target['file']}>)" if 'file' in target
                                       else target['version']))
            if 'position' in point:
                pos = point['position']
                lines.append(f"- {pos['scene']} · 上次写到「{pos['last']}」，待补{pos['remaining']}")
            question = group.get('question')
            if question:
                lines.append('- '+question['text'])
                lines.extend(f"  - {n} {option}" for n,option in question.get('options',{}).items())
        lines.append(f"- 候选 {len(item['candidates'])} 份，正式选择 {int(bool(item['chosen']))} 份")
        for ref in item['candidates']:
            lines.append(f"- 候选 [{ref['version']}](<{ref['file']}>)")
        if item['chosen']:
            ref = item['chosen']
            lines.append(f"- 正式 [{ref['version']}](<{ref['file']}>)")
        if item['withdrawal']:
            lines.append(f"- [撤回依据](<{item['withdrawal']['decision']}>)")
    for r,ref in view['rounds'].items():
        lines.append(f"- [{r} 送审清单](<{ref['file']}>)")
    return '\n'.join(lines)+'\n'


def project_operation(op,q,root):
    base=local((root/q.get('project','.')).resolve(),'剧本创作')
    ensure(type(q.get('apply',False)) is bool,'apply 必须为布尔值')
    apply=q.get('apply') is True
    out=dict(diagnostics=[],professional='NOT_EVALUATED',applied=False)
    if q.get('view')=='work':
        ensure(op=='resolve' and q['task']=='publish' and not apply,'工作查询仅允许只读 resolve')
        out.update(work_view(base,q))
        return out
    with writer(base,apply):
        if op=='revise':
            revise(base,q,out)
        elif op=='freeze' or q.get('task')=='review':
            r=q['round']
            manifest=round_path(base,r)/'送审清单.json'
            items=q['items'] if op=='freeze' else load_json(manifest)
            ensure(sorted(items)==sorted(q['select']),'范围不符')
            snap=snapshot(base,r,items)
            if op=='freeze':
                if any(x['version'].startswith('v') and x['version']!='v001' for x in items.values()) and int(r[-3:])>1:
                    prior_revision(base,r,items)
                if manifest.exists():
                    ensure(load_json(manifest)==items,'该轮已冻结')
                elif apply:
                    replace_file(manifest,encoded(items))
                out.update(snap)
            else:
                out.update(review_batch(base,r,items,q['report']))
                if q['report']['mode']!='独立':
                    out['diagnostics'].append(diagnostic('review','mode',q['report']['mode'],'独立','模拟不能证明独立'))
        else:
            publication(base,op,q,out)
    if op!='recover': out['applied']=apply
    return out


def selection_path(key,row):
    if row['route']=='原件' and not re.fullmatch(r'v[0-9]{3,}',row['version']):
        ensure(present(row['version']),'缺原件修订')
        location(key,'v001')  # validate the logical key, never interpolate an external label
        return '原件/'+identity([key,row['version'],row.get('lines')])
    return location(key,row['version'])


def prepare_version(base,key,row,copies,read):
    """Bind owned files to the destination. Leave cross-object evidence in place."""
    if row['route']=='原件':
        return
    source = Path(row['file'])
    dest = Path('定稿')/location(key,row['version'])
    ensure(source==Path('草稿')/location(key,row['version']),'只从对应候选版本发布')
    release = row['basis'].index(row['release']) if row.get('release') in row['basis'] else None
    basis = row['basis'] = [dict(ref) for ref in row['basis']]
    if release is not None:
        row['release'] = basis[release]
    owned = set()
    for ref in [row,*basis]:
        path = Path(ref['file'])
        if path.parent!=source.parent:
            continue
        ensure('lines' not in ref and path.name not in owned,'本版实物须唯一且完整')
        owned.add(path.name)
        text = read(ref)
        ref['file'] = (dest.parent/path.name).as_posix()
        target = local(base,ref['file'])
        if target.exists():
            ensure(actual(base,ref)==text,'同版实物冲突')
        else:
            copies[target] = text


def commit_selection(base,state,out,copies,before,proof,work):
    folder=local(base,'定稿')
    folder.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder,prefix='.暂存-') as tmp:
        staged={}
        for target,text in copies.items():
            path=Path(tmp)/target.relative_to(folder)
            replace_file(path,text)
            staged[target]=path
        for target,path in staged.items():
            ensure(path.read_bytes()==copies[target].encode(),'暂存读回不符 '+target.name)
        current,_=selection_snapshot(base)
        ensure(identity(current)==before,'切换前选稿已变')
        ensure(load_json(local(base,state['receipts'][state['last']]))==proof,'决定已变')
        if work is not None:
            ensure(identity(load_json(local(base,'工作依据.json')))==proof['expected_work'],'工作依据已变')
        installed=[]
        try:
            for target,path in staged.items():
                target.parent.mkdir(parents=True,exist_ok=True)
                os.link(path,target)  # never overwrite an existing historical version
                installed.append(target)
            verify_group(base,state,[k for k in proof['scope'] if k in state['items']])
            write_index(base,state,out,before,work)
        except (OSError,ValueError,KeyError,TypeError):
            # Never remove a committed file, even if the rename raised after succeeding.
            if identity(selection_snapshot(base)[0])==before:
                for target in installed:
                    if target.exists() and staged[target].samefile(target):
                        target.unlink()
            raise


def verify_group(base,state,keys,*,read=None,recover=False,continuing=False):
    """Verify shared dependencies once, but check each key against its own authority."""
    items=state['items']
    todo=list(keys)
    texts,proofs={},{}
    read=read or selection_reader(base)
    reverse={}
    if not recover and todo:
        for key,row in items.items():
            for mate in row.get('joint',[]):
                reverse.setdefault(mate,[]).append(key)
    while todo:
        key=todo.pop()
        if key in texts:
            continue
        ensure(key in items and (recover or key not in state['pending']),'缺件或待复验 '+key)
        row=items[key]
        token=row['receipt']
        if token not in proofs:
            proof=load_json(local(base,state['receipts'][token]))
            ensure(identity(proof)==token,'决定已变 '+key)
            proofs[token]=proof
        proof=proofs[token]
        ensure(key in proof['scope'],'决定范围不符 '+key)
        texts[key]=verify_item(base,key,row,proof,read,items,continuing=continuing and key in keys)
        if not recover:
            todo.extend(row.get('uses',{}))
            todo.extend(row.get('requires',{}))
            todo.extend(row.get('joint',[]))
            todo.extend(reverse.get(key,[]))
    return texts


def publication(base,op,q,out):
    state,transition=selection_snapshot(base,recover=op=='recover')
    ensure(not q.get('completed') or state['receipts'],'缺原选择依据')
    before=identity(state)
    old=state['items']
    read=selection_reader(base)
    continuing=q.get('purpose')=='continue'
    if op in ('publish','impact'):
        patch=q['items']
        ensure(patch,'空范围')
        merged=analyze(old,patch,out)
        if op=='impact':
            return
        if out['diagnostics']:
            conflicts = [(d['field'],d['actual']) for d in out['diagnostics']]
            raise ValueError('接续或依赖冲突 '+str(conflicts))
        for key,row in patch.items():
            if row:
                for mate in row.get('joint',[]):
                    ensure(mate!=key and mate in merged,key+' 共同义务缺少 '+mate)
        p=grant(base,q['decision'],'定稿',patch)
        token=identity(p)
        if state.get('last') == token:
            saved = local(base, state['receipts'][token])
            ensure(identity(load_json(saved)) == token, '原选择依据已变')
            for key,item in patch.items():
                if item:
                    verify_item(base,key,old[key],p,read,old,continuing=continuing)
            out.update(repeated=True,revision=state['revision'])
            return
        ensure(not transition,'上次切换待恢复，请先 recover')
        ensure(state['revision']==q['expected']==p.get('expected',q['expected']) and token not in state['receipts'],
               '过期选择，请重读当前组合 '+state['revision'])
        ensure(q['decision'] not in state['receipts'].values(),'决定路径不可改写')
        upstream = {parent for row in patch.values() if row for field in ('uses','requires')
                    for parent in row.get(field,{})}
        verify_group(base,state,upstream-set(patch),read=read,continuing=True)
        state['receipts'][token]=q['decision']
        copies={}
        for k,row in patch.items():
            if row is None:
                ensure(p['value']=='撤回' and p['previous'][k]==old[k]['sha256'],'撤回依据错误')
                state['withdrawals'][k]=token
                continue
            ensure(p['value'] in ('确认','接受风险'),'未确认')
            row=dict(row)
            if row['route']!='原件':
                folder=Path('草稿')/Path(location(k,row['version'])).parent
                bound={Path(ref['file']) for ref in row.get('basis',[])}
                for name in ('人物索引.json','改编与容量.md','因果依据.json','事件分配.json',
                             '审读依据.md','连续性.json','改动对照.md'):
                    if local(base,folder/name).exists():
                        ensure(folder/name in bound,k+' 本版旁件未绑定 '+name)
            verify_item(base,k,row,p,read,merged,publishing=True,continuing=continuing or k in upstream)
            path=selection_path(k,row)
            ensure(state['versions'].setdefault(path,row['sha256'])==row['sha256'],'版本号已占用')
            prepare_version(base,k,row,copies,read)
            merged[k]=dict(row,receipt=token)
            state['withdrawals'].pop(k,None)
        state.update(items=merged,last=token,pending=out['pending'],revision=identity([state['revision'],token]))
        work=None
        if 'adopt' in p:
            work=adopt_selection(base,load_json(local(base,'工作依据.json')),state,p)
        out.update(revision=state['revision'],repeated=False)
        if q.get('apply'):
            commit_selection(base,state,out,copies,before,p,work)
        return
    ensure(op in ('recover','resolve','export'),'未知选择操作')
    if q.get('moves'):
        ensure(op=='recover' and state['revision']==q['expected'],'移动依据不符')
        for k,name in q['moves'].items():
            old[k]['file']=name
    if op=='recover':
        for token in set(state['withdrawals'].values()):
            ensure(identity(load_json(local(base,state['receipts'][token])))==token,'撤回证明已变')
        keys=sorted(old)
    else:
        keys=sorted(q['select']) if op=='export' else list(q['select'])
        ensure(keys and sorted(q.get('expected_units',keys))==sorted(keys) and not set(keys).intersection(state['pending']),'缺集或存在待核项')
    bodies=verify_group(base,state,keys,read=read,recover=op=='recover',continuing=continuing)
    out.update(units=[],scanned_bytes=0)
    for k in keys:
        row=old[k]
        text=bodies[k]
        out['scanned_bytes']+=len(text.encode())
        unit=dict(unit=k,text=text,version=row['version'],sha256=row['sha256'])
        if q.get('purpose')=='continue' and row['route']!='原件' and re.fullmatch(r'(EP|SEQ)\d{4}',k):
            unit['basis']=row['basis']
        if q.get('rolling') and re.fullmatch(r'(EP|SEQ)(?!0000)[0-9]{4}',k):
            extract=runpy.run_path(str(Path(__file__).with_name('rolling_checkpoint.py')))['extract_ep_summary']
            unit['rolling']=extract(int(k[-4:]),text)
            unit['rolling'].update({f:row.get(f,{}) for f in ('requires','provides')})
        out['units'].append(unit)
    out.update(revision=state['revision'],export_revision=identity([state['revision'],keys]))
    if op=='recover':
        out.update(items=old,pending=state['pending'])
        out.pop('applied')
        if q.get('apply'):
            work=None
            if 'work' in transition:
                work=switched_work(base,state,transition,load_json(local(base,'工作依据.json')))
            write_index(base,state,out,work=work)
    if op=='export':
        export_bundle(base,q,out,state,{k:bodies[k] for k in keys})




SCENE=re.compile(r'^(?:第'+NUM+r'场|(?:(?:EP|SEQ)\d+[-_])?SC\d+|内景|外景|【场景】|\[场景\])')


def parse_page(body,issues):
    scene=''
    index=0
    speeches=[]
    scenes={}
    active={}
    for n,line in enumerate(body.splitlines(),1):
        text=line.strip().lstrip('#').strip()
        if SCENE.match(text):
            index=n
            scene=text
        elif text and not unit_number(text) and text not in ('本集结束','本段结束') and not text.startswith(('出场：','出场:','[人物]','【人物】')):
            active[n]=index
        scenes[n]=scene
        if re.match('【D1|SOURCE_TRACE:|机位：|【创作笔记】',text):
            issues.append(diagnostic('write',f'candidate:{n}',text,'干净正文','分开审读说明','FAIL'))
            continue
        m=re.match(r'^([^：:（(，。△▲【]{1,16})(?:[（(]([^）)]*)[）)])?[：:](.+)',text)
        if not m or m[1] in ('出场','音效','场景','时间','地点') or n not in active:
            continue
        who,style,words=m.groups()
        style=style or ''
        if who in ('人物','角色','主角','VO','OS') or re.search(r'\s(OS|VO)$',who):
            issues.append(diagnostic('dialogue',f'candidate:{n}.speaker',who,'实际人物','核实声源'))
        channel='开口'
        if who in ('旁白','屏显','字幕'):
            channel=who
        elif 'VO' in style.replace('.','').upper():
            channel='旁白'
        elif '内心' in style:
            channel='内心'
        elif '门外' in style or '场外' in style:
            channel='场外实声'
        elif 'OS' in style.replace('.','').upper():
            issues.append(diagnostic('dialogue',f'candidate:{n}.channel',style,'内心或场外实声','核实声源'))
        lengths=[] if channel in ('屏显','字幕') else [len(v) for v in re.findall(r'\w+',re.sub(r'（.*?）','',words))]
        if max(lengths,default=0)>25 and channel=='开口':
            issues.append(diagnostic('dialogue',f'candidate:{n}',lengths,25,'复听换气','WARN'))
        speeches.append(dict(line=n,speaker=who,scene=scene,words=words,channel=channel,breaths=lengths))
    return speeches,scenes,active


def dialogue_hints(rows,body):
    hints=[]
    lines=body.splitlines()
    group=[]
    def check_group():
        words=''.join(w for _,w in group)
        if len(re.findall(r'\w',words))>=40 and not re.search('[啊呀吧呢吗嘛啦哎哟哦嗯呗哈喽哇哪罢么]',words):
            hints.append(dict(code='C28b',lines=[n for n,_ in group],status='WARN'))
        group.clear()
    for row in rows:
        if row['channel'] not in ('开口','场外实声'):
            continue
        n=row['line']
        if group and any(l.strip() for l in lines[group[-1][0]:n-1]):
            check_group()
        words=re.sub(r'（.*?）|\(.*?\)','',row['words'])
        group.append((n,words))
        if re.search(r'是否|因此|从而|鉴于|予以|加以|可否|何以|颇为|甚为|以及|然而|由于|进行|兹',words):
            hints.append(dict(code='C28a',lines=[n],status='WARN'))
        if any(re.fullmatch(r'\w{20,}',part.strip()) for part in re.split('[。！？!?]',words)):
            hints.append(dict(code='C28c',lines=[n],status='WARN'))
    check_group()
    return hints


def check_time(q,out,active):
    duration=out.get('policy',{}).get('duration',q.get('duration'))
    if not duration or 'signed' in out and 'reading' not in q:
        return
    issues=out['diagnostics']
    try:
        times={}
        spans={}
        estimates={}
        for item in q['reading']:
            n=item['line']
            a,b=item['start_ms'],item['end_ms']
            ensure(n in active and n not in spans and 0<=a<b,'行号或时间错误')
            spans[n]=(a,b)
            if 'rate' in item:
                rate=item['rate']
                ensure(2.5<=rate<=7,'核实特定短句语速')
                extra=[item.get(k,0) for k in ('pause_ms','stress_ms','tail_ms')]
                ensure(min(extra)>=0,'停顿不能为负')
                words=next(row for row in out['candidate_lines'] if row['line']==n)
                ms=int((Decimal(1000)*sum(words['breaths'])/Decimal(str(rate))).to_integral_value(rounding='ROUND_CEILING'))+sum(extra)
                estimates[str(n)]=dict(estimate_ms=ms)
                if ms>b-a:
                    issues.append(diagnostic('shootability',f'reading:{n}',b-a,ms,'复读指定演法','WARN'))
        ensure(set(active)==set(spans),'缺正文行 '+str(sorted(set(active)-set(spans))))
        for idx in set(active.values()):
            end=0
            for a,b in sorted(spans[n] for n in spans if active[n]==idx):
                ensure(a<=end,'场内时间空缺')
                end=max(end,b)
            times[str(idx)]=end
        total=sum(times.values())
        out.update(total_ms=total,scene_ms=times,estimates=estimates)
        def compare(field,value,target):
            if target=='自然':
                return
            lo,hi=target if isinstance(target,list) else (target,target)
            if not lo*1000<=value<=hi*1000:
                issues.append(diagnostic('shootability',field,value,target,'桌读与目标不符','WARN'))
        compare('reading',total,duration)
        for d in q.get('decisions',[]):
            if d['key']=='duration' and ('scene' in d or 'line' in d):
                if 'line' in d:
                    n=d['line']
                    a,b=spans[n]
                    value=b-a
                    field=f'reading:{n}-{n}'
                else:
                    n=next(i for i,v in enumerate(out['candidate'].splitlines(),1) if v==d['scene'])
                    value=times[str(n)]
                    field=f'reading:{n}'
                out.setdefault('local_timing',[]).append(dict(total_ms=value))
                compare(field,value,d['value'])
    except (KeyError,ValueError,StopIteration) as e:
        issues.append(diagnostic('shootability','reading',str(e),'逐行同场覆盖','核对桌读'))


def external(q,out,body):
    out['signed']=False
    issues=out['diagnostics']
    unit,=out['units']
    src=unit['text']
    a,b=src.splitlines(),body.splitlines()
    old,scenes,_=parse_page(src,[])
    choices=q['decisions']
    counts=dict(q.get('line_counts',{}))
    relevant=[d for d in choices if source_label(d['scope']) in ('*',unit['unit'])]
    local_rules=any('line' in d or 'scene' in d for d in relevant)
    if (not counts and not local_rules and len(b)>len(a)
            and any(d['key']=='action' and d['value']=='只补' for d in relevant)):
        # Attach leading performance notes to the following original, trailing notes to the last.
        start=0
        for i,line in enumerate(a,1):
            try:
                end=b.index(line,start)+1
            except ValueError:
                break
            counts[str(i)]=(end if i<len(a) else len(b))-start
            start=end
    regions=out['ranges']=[]
    pos=1
    for i in range(1,len(a)+1):
        size=counts.get(str(i),1)
        ensure(positive(size),'line_counts')
        regions.append(dict(original=[i,i],candidate=[pos,pos+size-1],policy={}))
        pos+=size
    policies={}
    def issue(field,reason,status='UNKNOWN'):
        issues.append(diagnostic('external',field,reason,'获准范围与原句','核实用户选择',status))
    for d in relevant:
        key,v=d['key'],d['value']
        scope=source_label(d['scope'])
        n=d.get('line')
        scene=d.get('scene')
        if ('line' in d and (not positive(n) or n>len(a)) or
                'scene' in d and (not scene or scene not in scenes.values() or n and scenes[n]!=scene)):
            issue('decisions','原场不符')
            return
        ix=(scope,scene,n,key)
        if ix in policies or d.get('revoked') or d.get('source')!='user' or v is None or not all(present(d.get(k)) for k in ('evidence','decision_id','decided_at')):
            issue('decisions',key+' 缺授权、撤销或冲突')
            return
        basis=src
        if key=='accept':
            basis=body
            if n:
                lo,hi=regions[n-1]['candidate']
                basis='\n'.join(b[lo-1:hi])
            elif scene:
                basis='\n'.join(line for i,r in enumerate(regions,1) if scenes[i]==scene
                                for lo,hi in [r['candidate']] for line in b[lo-1:hi])
        if d['revision']!=digest(basis) or key=='accept' and scope=='*':
            issue('decisions',key+' 版本或范围不符')
            return
        policies[ix]=d
    ordered=sorted(policies.values(),key=lambda d:('line' in d,'scene' in d,d['scope']!='*'))
    def choose_range(i):
        return {d['key']:d for d in ordered if ('line' not in d or d['line']==i) and ('scene' not in d or d['scene']==scenes.get(i))}
    base=choose_range(None)
    policy=out['policy']={k:d['value'] for k,d in base.items()}
    if not any(d['key']=='action' for d in ordered):
        issue('decisions','缺少处理选择')
        return
    if any(d['key']=='action' and d['value']=='仅评估' for d in ordered) and 'candidate' in q:
        issue('action','仅评估不得交候选','FAIL')
        return
    if 'candidate' not in q:
        if policy.get('action')=='仅评估' and all(d['value']=='仅评估' for d in ordered if d['key']=='action'):
            out['assessment_only']=True
        elif policy.get('action')=='沿用' and all(d['value']=='沿用' for d in ordered if d['key']=='action'):
            out['reuse_original']=True
        else:
            issue('action','无可核候选')
        return
    if 'duration' in q and policy.get('duration')!=q['duration']:
        issue('duration','外稿时长另取授权')
    for d in ordered:
        if d['key']=='duration':
            t=d['value']
            if not (positive(t) or t=='自然' or isinstance(t,list) and len(t)==2 and all(map(positive,t)) and t[0]<=t[1]):
                issue('duration',t,'FAIL')
    if local_rules and len(b)!=pos-1:
        issue('line_counts','缺少行数对应')
        return
    if policy.get('action')=='沿用' and len(b)!=pos-1:
        issue('action','沿用范围外有变动','FAIL')
    if policy.get('action')=='只补':
        if len(b)!=pos-1:
            issue('line_counts','补充行未对齐','FAIL')
        rest=iter(b)
        if not all(line in rest for line in a) or [a[x['line']-1] for x in old]!=[b[x['line']-1] for x in out['candidate_lines']]:
            issue('action','原文有改动','FAIL')
    if policy.get('permission')=='轻度润色' and policy.get('action')=='改写':
        if len(a)!=len(b):
            issue('permission','行数变动','FAIL')
        elif any(x['words']==y['words'] and x['line']!=y['line'] for x in old for y in out['candidate_lines'] if x['words']!=b[x['line']-1].split('：')[-1]):
            issue('permission','疑似调序')
    old_lines={x['line']:x for x in old}
    new_lines={x['line']:x for x in out['candidate_lines']}
    for i,region in enumerate(regions,1):
        selected=choose_range(i)
        grid=region['policy']={k:d['value'] for k,d in selected.items()}
        act=grid.get('action','沿用')
        mode=grid.get('permission')
        lo,hi=region['candidate']
        chunk=b[lo-1:hi]
        same=chunk==[a[i-1]]
        violation=False
        if act=='沿用':
            violation=not same
        elif act=='只补':
            violation=(a[i-1] not in chunk or
                       sum(j in new_lines for j in range(lo,hi+1))!=int(i in old_lines) or
                       sum(bool(SCENE.match(line.strip().lstrip('#').strip())) for line in chunk)
                       !=int(bool(SCENE.match(a[i-1].strip().lstrip('#').strip()))))
        elif act!='改写':
            issue('action',act)
            return
        elif mode=='原文锁定':
            if 'scene' in selected['permission'] or 'line' in selected['permission']:
                violation=not same
            else:
                issue('permission','改写与锁定冲突')
                return
        elif mode=='轻度润色':
            violation=not same and (i not in old_lines or lo not in new_lines or any(old_lines[i][key]!=new_lines[lo][key] for key in ('speaker','scene','channel')))
        elif mode=='自定义':
            limits=selected['permission']['limits']
            ensure(limits['allow'] and limits['forbid'],'缺自定义范围')
            violation=(not same and i not in limits['lines']) or len(b)!=pos-1
        elif mode=='深度改编':
            ensure(selected['permission'].get('boundary'),'缺改编边界')
        else:
            ensure(mode=='导演式影视化改编','缺改写许可')
        if not same:
            region.update(scene=scenes[i],decisions={k:d['decision_id'] for k,d in selected.items()},
                          compare=[max(1,i-1),min(len(a),i+1)])
            if grid.get('accept')!='确认':
                region['retain_original']=a[i-1]
        if violation:
            issue(f'original:{i}','超出许可','FAIL')
    if policy.get('accept')!='确认' or any(x['policy'].get('accept')!='确认' for x in regions):
        issue('accept','待整版确认')


def check_page(q,out,root):
    ext=q.get('task')=='external' or q.get('mode')=='外稿' or 'decisions' in q
    if ext:
        out['signed']=False
    ensure(q.get('mode')!='改编' or out.get('units'),'缺少改编来源')
    if q.get('task')=='write':
        previous(q,out,root)
    body=read_part(q['candidate'],root)[0] if 'candidate' in q else ''
    rows,scenes,active=parse_page(body,out['diagnostics'])
    out.update(dialogue_hints=dialogue_hints(rows,body),candidate_lines=rows,candidate_sha256=digest(body),candidate=body)
    if ext:
        if 'reading_basis' in q:
            folder=Path(q['candidate']['file']).parent
            ensure(Path(q['reading_basis']['file'])==folder/'审读依据.md','审读依据与候选错版')
            ensure(q['reading_basis']['revision']==out['candidate_sha256'],'审读依据与正文错版')
            reading=actual(root,q['reading_basis'])
            ensure(work_body(reading),'审读依据缺正文')
            out['reading_basis']=reading
        external(q,out,body)
        if 'policy' not in out or 'candidate' not in q:
            return
    else:
        ensure(body,'缺候选')
    issues=out['diagnostics']
    if positive(q.get('episode')) and not matches_unit(body,str(q['episode'])):
        issues.append(diagnostic('write','candidate.episode',body.splitlines()[0],q['episode'],'集号不符','FAIL'))
    if 'previous' in out:
        before=parse_page(out['previous']['text'],[])[0]
        out['reprises']=[]
        for row in rows:
            matches=[x for x in before if x['words']==row['words']]
            if matches:
                out['reprises'].append(dict(previous=matches,current=row))
                issues.append(diagnostic('write','reprises',row['words'],'有新动作或代价','复读前后两集','WARN'))
    if 'evidence' in q:
        for label in ('D1','D2','D3','D4','D5'):
            ensure(q['evidence'][label],label)
            for ref in q['evidence'][label]:
                n=ref['line']
                if not positive(n) or n>len(body.splitlines()) or not present(ref['quote']) or ref['quote'] not in body.splitlines()[n-1]:
                    issues.append(diagnostic('write',f'evidence.{label}:{n}',ref['quote'],'同版原句','复核实际落位','FAIL'))
    for i,rule in enumerate(q.get('protect' if ext else 'key_lines',[])):
        if rule.get('kind','逐字')!='逐字':
            issues.append(diagnostic('dialogue','protect',rule['constraint'],'人工复核','语义或揭示时点'))
            continue
        quote=rule['quote']
        source=next(x['text'] for x in out['units'] if x['unit']==source_label(rule.get('unit',out['units'][0]['unit'])))
        ensure(quote in (source.splitlines()[rule['line']-1] if 'line' in rule else source),'来源原句错误')
        matches=[x for x in rows if x['words']==quote]
        out.setdefault('correspondence',[]).append(dict(matches=matches))
        expected=[rule]+rule.get('echoes',[])
        if len(matches)!=len(expected) or any(any(x[k]!=e[k] for k in ('scene','speaker')) or x['channel']!=e.get('channel','开口') for x,e in zip(matches,expected)):
            issues.append(diagnostic('dialogue',f'key_lines[{i}]',matches,expected,'先主用再回声','FAIL'))
    check_time(q,out,active)
    if ext:
        out['signed']=all(d['status']=='WARN' for d in issues)
    if 'reference_market' in q:
        ensure(q['reference_market'] in ('domestic','overseas'),'未知观察口径')
        api=runpy.run_path(str(Path(__file__).with_name('validate_episode.py')))
        out['reference']={}
        api['validate'](body,market=q['reference_market'],observations=out['reference'])



def execute(op,q,root):
    task=q.get('task','source')
    out=dict(diagnostics=[],professional='NOT_EVALUATED')
    try:
        if task=='review' and 'seat' in q:
            ensure(op=='assemble' and q.get('round'),'首读必须指明冻结轮次')
        if q.get('view')=='work':
            out=project_operation(op,q,root)
        elif op=='assemble' and task=='review' and q.get('round'):
            reviewer(q,out,root)
        elif (task=='review' and op=='check') or op in ('publish','freeze','revise','export','recover') or task=='publish' and op!='assemble':
            out=project_operation(op,q,root)
        else:
            if 'idea' in q and 'source_for' not in q:
                out['idea']=q['idea']
            if q.get('sources') or 'expected' in q or 'source_for' in q or op=='resolve':
                materials(q,root,out)
            if 'facts' in q:
                inspect_facts(op,q,out,root)
            if op=='assemble':
                if 'facts' in q:
                    out['diagnostics'].sort(key=lambda d: d['field'] not in q['facts'])
                assembly(q,out,root)
            elif op=='check' and (task in ('dialogue','external','write','shootability') or 'decisions' in q):
                check_page(q,out,root)
            elif op not in ('resolve','impact','check'):
                raise ValueError('未知操作')
    except (ValueError,KeyError,OSError,TypeError,AttributeError,IndexError,UnicodeError,StopIteration) as e:
        out['diagnostics'].append(diagnostic(task if task in BOOKS else 'source',op,str(e),'完整请求及同版实物','核对输入和授权'))
    states={d['status'] for d in out['diagnostics']}
    out['mechanical']=next((v for v in (('FAIL','UNKNOWN','WARN') if op=='impact' or 'signed' in out or task=='write' and not q.get('partial') else ('UNKNOWN','FAIL','WARN')) if v in states),'PASS')
    print(json.dumps(out,ensure_ascii=False))
    return {'UNKNOWN':2,'FAIL':1}.get(out['mechanical'],0)


def main(args):
    try:
        op,path=args
        raw=sys.stdin.read() if path=='-' else Path(path).read_text(encoding='utf-8-sig')
        data=json.loads(raw)
        ensure(isinstance(data,dict),'请求应为对象')
        return execute(op,data,Path.cwd() if path=='-' else Path(path).resolve().parent)
    except (OSError, ValueError, ArithmeticError) as error:
        issue=diagnostic('source','request',str(error),'UTF-8 JSON','核对操作与请求')
        print(encoded(dict(mechanical='UNKNOWN',professional='NOT_EVALUATED',diagnostics=[issue])))
        return 2


if __name__=='__main__':
    sys.exit(main(sys.argv[1:]))
