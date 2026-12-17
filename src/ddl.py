"""Small, non-executing reader for a documented PostgreSQL DDL subset."""
from dataclasses import dataclass, field
import re
from dataclasses import replace


MAX_BYTES = 16 * 1024 * 1024
MAX_TOKENS = 250_000
MAX_DEPTH = 100
WORD = re.compile(r'[^\W\d][\w$]*', re.UNICODE)
DOLLAR = re.compile(r'\$(?:[a-zA-Z_]\w*)?\$')
COPY_END = re.compile(r'^\\\.\r?$', re.M)
BLOCK = re.compile(r'/\*|\*/')
META = re.compile(r'\\(?:un)?restrict[ \t]+[A-Za-z0-9]+[ \t]*\r?(?:\n|$)')


class Invalid(Exception):
    pass


def require(cond):
    if not cond:
        raise Invalid()


@dataclass(frozen=True)
class T:
    raw: str
    line: int
    quoted: bool = False

    @property
    def k(self):
        return None if self.quoted else self.raw


def lex(s):
    """Emit one statement at a time; literals, comments and COPY data are opaque."""
    i, line, depth, count, n = 0, 1, 0, 0, len(s)
    empty_path = False
    out = []
    while i < n:
        c = s[i]
        start = i
        if c.isspace():
            line += c == '\n'
            i += 1
            continue
        if s.startswith('--', i):
            i = s.find('\n', i)
            if i < 0:
                i = n
            continue
        if s.startswith('/*', i):
            nest = 1
            i += 2
            while nest:
                m = BLOCK.search(s, i)
                require(m)
                nest += 1 if m[0] == '/*' else -1
                i = m.end()
            line += s.count('\n', start, i)
            continue
        if c == '\\' and not out:
            m = META.match(s, i)
            require(m)
            i = m.end()
            line += s.count('\n', start, i)
            continue
        if c == ';':
            require(not depth)
            i += 1
            if not out:
                continue
            if out[0].k == 'copy':
                keys = [t.k for t in out]
                require(any(a == 'from' and b == 'stdin' for a,b in zip(keys, keys[1:])))
                require('binary' not in keys and 'csv' not in keys)
                first = s.find('\n', i)
                require(first != -1 and not s[i:first].strip())
                terminator = COPY_END.search(s, first + 1)
                require(terminator)
                i = terminator.end()
                line += s.count('\n', start, i)
                out = []
                continue
            if matches(out,0,'select','pg_catalog','.','set_config','(','#search_path',',','#empty',',','false',')') and len(out)==11:
                empty_path = True
                out = []
                continue
            if empty_path:
                check_qualified(out)
            yield out
            out = []
            continue
        count += 1
        require(count <= MAX_TOKENS)
        if c in ('"', "'") or (c in 'eE' and s[i+1:i+2] == "'"):
            escaped = c in 'eE'
            if escaped:
                i += 1
            q = s[i]
            i += 1
            beg = i
            while i < n:
                if escaped and s[i] == '\\':
                    i += 2
                    continue
                if s[i] == q:
                    if i + 1 < n and s[i+1] == q:
                        i += 2
                        continue
                    break
                i += 1
            require(i < n)
            if q == '"':
                value = s[beg:i].replace('""','"')
                require(value and len(value.encode('utf-8')) <= 63 and value.isprintable())
                out.append(T(value, line, True))
            else:
                literal = s[beg:i] if not escaped else None
                out.append(T('#empty' if literal=='' else '#search_path' if literal=='search_path' else '#md5' if literal=='md5' else '#literal', line))
            i += 1
            line += s.count('\n', start, i)
            continue
        m = DOLLAR.match(s,i) if c == '$' else None
        if m:
            end = s.find(m[0], m.end())
            require(end >= 0)
            i = end + len(m[0])
            out.append(T('#literal', line))
            line += s.count('\n', start, i)
            continue
        m = WORD.match(s, i)
        if m:
            out.append(T(m[0].translate(ASCII_FOLD), line))
            i = m.end()
            continue
        if c == '(':
            depth += 1
            require(depth <= MAX_DEPTH)
        elif c == ')':
            depth -= 1
            require(depth >= 0)
        out.append(T(c, line))
        i += 1
    require(not depth)
    if out:
        require(out[0].k != 'copy')
        if empty_path:
            check_qualified(out)
        if not (matches(out,0,'select','pg_catalog','.','set_config','(','#search_path',',','#empty',',','false',')') and len(out)==11):
            yield out


ASCII_FOLD = str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')


def key(a,i):
    return a[i].k if 0 <= i < len(a) else None


def matches(a,i,*words):
    return i + len(words) <= len(a) and all(key(a,i+j) == v for j,v in enumerate(words))


def ident(a,i):
    require(i < len(a))
    t = a[i]
    require(t.quoted or WORD.fullmatch(t.raw))
    require(len(t.raw.encode('utf-8')) <= 63)
    return t.raw


def check_qualified(a):
    for i, tok in enumerate(a):
        if tok.k in ('references','table','on') and (tok.k != 'on' or key(a,0)=='create' and key(a,1) in ('unique','index')):
            j = i + 1 + (key(a,i+1)=='only')
            require(key(a,j+1)=='.')


def qualified(a,i):
    name = ident(a,i)
    if key(a,i+1) == '.':
        return (name, ident(a,i+2)), i+3
    return ('public',name), i+1


def group(a,i,opener='(',closer=')'):
    require(key(a,i) == opener)
    depth = 1
    for j in range(i+1, len(a)):
        depth += (key(a,j) == opener) - (key(a,j) == closer)
        if not depth:
            return a[i+1:j], j+1
    raise Invalid()


def split(a):
    start = 0
    closers = []
    for i,t in enumerate(a):
        if t.k in ('(','['):
            require(len(closers)<MAX_DEPTH)
            closers.append(')' if t.k=='(' else ']')
        elif t.k in (')',']'):
            require(closers and closers.pop()==t.k)
        elif not closers and t.k == ',':
            require(i > start)
            yield a[start:i]
            start = i+1
    require(not closers and start < len(a))
    yield a[start:]


def columns(a,i):
    body, end = group(a,i)
    result = []
    for x in split(body):
        require(len(x) == 1)
        result.append(ident(x,0))
    require(len(result) == len(set(result)))
    return tuple(result),end


def display(s):
    if re.fullmatch('[a-z_][a-z0-9_$]*',s):
        return s
    return '"' + s.replace('"','""') + '"'


def fmt(cols):
    return ', '.join(display(c) for c in cols)


@dataclass
class Index:
    cols: tuple
    line: int
    kind: str = 'full'
    name: str = ''
    duplicate_eligible: bool = False
    constraint_name: str = ''
    unique: bool = False
    include: tuple = ()
    signature: tuple = ()
    is_primary: bool = False


@dataclass
class Table:
    name: tuple
    line: int
    cols: set = field(default_factory=set)
    pk: tuple = ()
    indexes: list = field(default_factory=list)
    fks: list = field(default_factory=list)
    fk_names: dict = field(default_factory=dict)
    column_types: dict = field(default_factory=dict)
    rls: bool = False
    rls_line: int = 0
    policies: set = field(default_factory=set)
    public_grants: dict = field(default_factory=dict)


def foreign(t,cs,a,i,line,cname=''):
    require(key(a,i) == 'references')
    target,i = qualified(a,i+1)
    ref = ()
    if key(a,i) == '(':
        ref,i = columns(a,i)
        require(len(ref) == len(cs))
    if i < len(a):
        require(key(a,i) in ('on','match','deferrable','initially','not','constraint','unique','primary','check','default','null'))
    if cname:
        require(cname not in t.fk_names)
        t.fk_names[cname] = line
    t.fks.append((cs, target, ref, line))
    return i


def addkey(t,cs,primary,line,cname=''):
    if primary:
        require(not t.pk)
        t.pk = cs
    t.indexes.append(Index(cs,line,name=cname,constraint_name=cname,unique=True,is_primary=primary))


def constraint(t,a,alter=False):
    require(a and key(a,len(a)-1)!='not')
    i = 0
    cname = ''
    if key(a,0) == 'constraint':
        cname = ident(a,1)
        i = 2
    line = a[0].line
    if matches(a,i,'primary','key') or key(a,i) == 'unique':
        pk = key(a,i) == 'primary'
        i += 2 if pk else 1
        if matches(a,i,'nulls','not','distinct'):
            i += 3
        cs,i = columns(a,i)
        addkey(t,cs,pk,line,cname)
        require(i == len(a) or key(a,i) in ('include','deferrable','not','initially','with','using'))
    elif matches(a,i,'foreign','key'):
        cs,i = columns(a,i+2)
        foreign(t,cs,a,i,line,cname)
    elif key(a,i) == 'check':
        group(a,i+1)
    else:
        require(not alter and not i and key(a,0) not in ('like','exclude','foreign','primary','constraint','select','create','alter','drop'))
        name = ident(a,0)
        require(name not in t.cols and len(a) > 1)
        require(key(a,1) not in ('primary','unique','references','not','null','default','check'))
        t.column_types[name],i = type_spec(a,1)
        t.cols.add(name)
        while i<len(a):
            k = key(a,i)
            if k=='constraint':
                cname = ident(a,i+1)
                i += 2
                require(key(a,i) in ('primary','unique','references','check','not','null','default','generated'))
                continue
            if matches(a,i,'primary','key'):
                addkey(t,(name,),True,a[i].line,cname)
                i += 2
            elif k=='unique':
                addkey(t,(name,),False,a[i].line,cname)
                i += 1
                if key(a,i)=='nulls':
                    i += 1 + (key(a,i+1)=='not')
                    require(key(a,i)=='distinct')
                    i += 1
            elif k=='references':
                i = foreign(t,(name,),a,i,a[i].line,cname)
            elif k=='match' and key(a,i+1) in ('full','simple'):
                i += 2
            elif k=='on' and key(a,i+1) in ('delete','update'):
                i += 2
                if key(a,i) in ('restrict','cascade'):
                    i += 1
                else:
                    require(matches(a,i,'no','action') or (key(a,i)=='set' and key(a,i+1) in ('null','default')))
                    i += 2
            elif k=='not' and key(a,i+1) in ('null','deferrable','enforced'):
                i += 2
            elif k in ('null','deferrable','enforced'):
                i += 1
            elif k=='initially' and key(a,i+1) in ('deferred','immediate'):
                i += 2
            elif k=='collate':
                _,i = qualified(a,i+1)
            elif k in ('storage','compression'):
                ident(a,i+1)
                i += 2
            elif k=='check':
                body,i = group(a,i+1)
                require(body)
            elif matches(a,i,'no','inherit'):
                i += 2
            elif k=='default':
                i = default_end(a,i+1)
            elif k=='generated':
                always = matches(a,i+1,'always','as')
                require(always or matches(a,i+1,'by','default','as'))
                i += 3 if always else 4
                if key(a,i)=='identity':
                    i += 1
                    if key(a,i)=='(':
                        _,i = group(a,i)
                else:
                    require(always)
                    body,i = group(a,i)
                    require(body)
                    i += key(a,i) in ('stored','virtual')
            else:
                # A missing comma must not turn a later field's PK into this one.
                raise Invalid()
            cname = ''


def default_end(a,i):
    """Skip common defaults. Opaque expression bodies are never evaluated."""
    i = default_term(a,i)
    while i<len(a):
        if matches(a,i,'at','time','zone'):
            i = default_term(a,i+3)
        elif key(a,i) in ('+','-','*','/','%'):
            i = default_term(a,i+1)
        elif matches(a,i,'|','|'):
            i = default_term(a,i+2)
        else:
            break
    return i


def default_term(a,i):
    require(i<len(a))
    if matches(a,i,'array','['):
        _,i = group(a,i+1,'[',']')
    elif key(a,i)=='(':
        body,i = group(a,i)
        require(body)
    elif a[i].raw.startswith('#') and not a[i].quoted:
        i += 1
    elif key(a,i) in ('+','-') or a[i].raw.isdigit():
        i += key(a,i) in ('+','-')
        require(i<len(a) and not a[i].quoted and a[i].raw.isdigit())
        while i<len(a) and a[i].raw.isdigit():
            i += 1
        if key(a,i)=='.':
            i += 1
            while i<len(a) and a[i].raw.isdigit():
                i += 1
    else:
        require(key(a,i) not in ('not','primary','unique','references','check','constraint','default','select'))
        _,i = qualified(a,i)
        if key(a,i)=='(':
            _,i = group(a,i)
        elif i<len(a) and a[i].raw.startswith('#') and not a[i].quoted:
            i += 1
    while matches(a,i,':',':'):
        _,i = type_spec(a,i+2)
    return i


TYPE_ALIASES = {'int':'integer','int4':'integer','serial':'integer','serial4':'integer',
 'int2':'smallint','smallserial':'smallint','serial2':'smallint','int8':'bigint',
 'bigserial':'bigint','serial8':'bigint','varchar':'character varying','bool':'boolean',
 'decimal':'numeric','float8':'double precision','float4':'real','bpchar':'character',
 'char':'character','varbit':'bit varying'}

# Only known PostgreSQL built-ins. An arbitrary _prefix may be a user's type.
CATALOG_ARRAY_ELEMENTS = frozenset(
    'int2 int4 int8 float4 float8 numeric bool text varchar bpchar bytea date time timetz '
    'timestamp timestamptz interval uuid json jsonb inet cidr bit varbit'.split())


def type_spec(a,i):
    """Return the base PostgreSQL type and first token after the type.

    Compare the same facts as pg_type.typname: ignore typmods and array bounds,
    but keep array vs scalar, schema qualification and the time zone distinction.
    """
    raw = ident(a,i)
    quoted = a[i].quoted
    qualified_type = key(a,i+1)=='.'
    builtin = not quoted
    if qualified_type:
        schema,raw = raw,ident(a,i+2)
        i += 2
        builtin = schema=='pg_catalog'
        if not builtin:
            raw = display(schema)+'.'+display(raw)
    elif key(a,i) in ('character','char','bit') and key(a,i+1)=='varying':
        raw = ('bit' if raw=='bit' else 'character')+' varying'
        i += 1
    elif matches(a,i,'double','precision'):
        raw = 'double precision'
        i += 1
    elif quoted:
        raw = display(raw)
    i += 1
    if key(a,i)=='(':
        mods,i = group(a,i)
        require(mods)
        if builtin and raw in ('time','timestamp','timetz','timestamptz'):
            require(len(mods)==1 and mods[0].k in ('0','1','2','3','4','5','6'))
    if builtin and not qualified_type and raw in ('timestamp','time') and key(a,i) in ('with','without'):
        require(matches(a,i+1,'time','zone'))
        if key(a,i)=='with':
            raw += 'tz'
        i += 3
    if builtin and raw.startswith('_') and raw[1:] in CATALOG_ARRAY_ELEMENTS:
        return TYPE_ALIASES.get(raw[1:],raw[1:])+'[]',i
    base = TYPE_ALIASES.get(raw,raw) if builtin else raw
    array = key(a,i)=='array'
    i += array
    while key(a,i)=='[':
        array = True
        i += 1
        while i<len(a) and not a[i].quoted and a[i].raw.isascii() and a[i].raw.isdigit():
            i += 1
        require(key(a,i)==']')
        i += 1
    return base+('[]' if array else ''),i

def add_index(t,a,i,name,unique):
    if key(a,i) == 'using':
        require(key(a,i+1) == 'btree')
        i += 2
    body,i = group(a,i)
    cs = []
    simple = True
    signature = []
    for part in split(body):
        if key(part,0)=='(' or key(part,1)=='(':
            cs.append(None)
            simple = False
            continue
        col = ident(part,0)
        j = 1
        if key(part,j) in ('asc','desc'):
            j += 1
        if key(part,j) == 'nulls' and key(part,j+1) in ('first','last'):
            j += 2
        require(j == len(part))
        signature.append(tuple(x.raw for x in part[1:]))
        simple &= len(part) == 1
        cs.append(col)
    included = ()
    if key(a,i) == 'include':
        included,i = columns(a,i+1)
        require(set(included) <= t.cols)
        simple = False
    kind = 'full'
    if key(a,i) == 'where':
        pred = a[i+1:]
        require(pred)
        while key(pred,0) == '(':
            sub, end = group(pred,0)
            if end != len(pred):
                break
            pred = sub
        if len(pred) == 4 and matches(pred,1,'is','not','null') and (pred[0].quoted or WORD.fullmatch(pred[0].raw)) and pred[0].raw == cs[0]:
            kind = 'nonnull'
        else:
            kind = 'partial'
        i = len(a)
    require(i == len(a))
    t.indexes.append(Index(tuple(cs),a[0].line,kind,name,bool(simple and not unique and kind=='full'),unique=unique,include=included,signature=tuple(signature)))


def related(catalog, table, column=None):
    return any(target==table and (column is None or not ref or column in ref)
               for t in catalog.values() for _,target,ref,_ in t.fks if t.name!=table)


def alter(catalog,t,action):
    if matches(action,0,'owner','to'):
        require(len(action)==3)
    elif key(action,0)=='add':
        if key(action,1) in ('constraint','primary','foreign','unique','check'):
            constraint(t,action[1:],True)
        else:
            constraint(t,action[2:] if key(action,1)=='column' else action[1:])
    elif key(action,0) in ('enable','disable','force') and matches(action,1,'row','level','security'):
        require(len(action)==4)
        if key(action,0)!='force':
            t.rls = key(action,0)=='enable'
            t.rls_line = action[0].line
    elif matches(action,0,'no','force','row','level','security'):
        require(len(action)==5)
    elif matches(action,0,'drop','constraint'):
        cname=ident(action,2)
        require(len(action)==3)
        idx=next((x for x in t.indexes if x.constraint_name==cname),None)
        if idx:
            if idx.is_primary:
                require(not related(catalog,t.name))
                t.pk=()
            t.indexes.remove(idx)
        elif cname in t.fk_names:
            line=t.fk_names.pop(cname)
            require(sum(f[3]==line for f in t.fks)==1)
            t.fks=[f for f in t.fks if f[3]!=line]
        else:
            raise Invalid()
    elif matches(action,0,'drop','column'):
        col=ident(action,2)
        require(len(action)==3 and col in t.cols and not related(catalog,t.name,col))
        require(col not in t.pk and not any(col in idx.cols or col in idx.include or idx.kind!='full' for idx in t.indexes)
                and not any(col in cs for cs,_,_,_ in t.fks))
        t.cols.remove(col)
        t.column_types.pop(col,None)
    elif matches(action,0,'rename','to'):
        new=(t.name[0],ident(action,2))
        require(len(action)==3 and new not in catalog)
        old=t.name
        del catalog[old]
        catalog[new]=t
        t.name=new
        for other in catalog.values():
            other.fks=[(cs,new if target==old else target,ref,l) for cs,target,ref,l in other.fks]
    elif matches(action,0,'alter','column'):
        col=ident(action,2)
        require(col in t.cols)
        if key(action,3)=='type' or matches(action,3,'set','data','type'):
            t.column_types[col],end=type_spec(action,4 if key(action,3)=='type' else 6)
            if key(action,end)=='collate':
                _,end=qualified(action,end+1)
            require(end==len(action) or (key(action,end)=='using' and end+1<len(action)))
        elif matches(action,3,'set','default'):
            require(default_end(action,5)==len(action))
        else:
            require((len(action)==6 and key(action,3) in ('set','drop') and matches(action,4,'not','null')) or
                    (len(action)==5 and matches(action,3,'drop','default')))
    else:
        raise Invalid()


def statement(catalog,a,meta=None):
    if meta is None:
        meta={}
    kind=key(a,0)
    if kind in ('begin','commit') and (len(a)==1 or len(a)==2 and key(a,1) in ('work','transaction')):
        marker=meta.get('transaction')
        require((kind=='begin') != bool(marker))
        meta['transaction'] = a[0].line if kind == 'begin' else None
        return
    if matches(a,0,'set','password_encryption'):
        require(len(a)==4 and key(a,2) in ('to','='))
        require(key(a,3) in ('#literal','#md5','md5','scram','default'))
        meta['legacy_auth_line']=a[0].line if key(a,3) in ('md5','#md5') else 0
        return
    if matches(a,0,'create','function') or matches(a,0,'create','or','replace','function'):
        start=4 if key(a,1)=='or' else 2
        n,i=qualified(a,start)
        args,i=group(a,i)
        require(key(a,i)=='returns')
        suffix=a[i:]
        require(any(x.k in ('#literal','#search_path','#empty','#md5') for x in suffix) and
                any(key(suffix,j)=='language' for j in range(len(suffix))))
        # Distinguish only syntactically identical signatures. Body remains opaque.
        signature=tuple((x.k,x.raw if x.quoted else '') for x in args)
        require(not any(x.raw.startswith('#') for x in args))
        definer=any(matches(suffix,j,'security','definer') for j in range(len(suffix)))
        setting=any(matches(suffix,j,'set','search_path') for j in range(len(suffix)))
        functions=meta.setdefault('functions',{})
        require(start==4 or (n,signature) not in functions)
        functions[(n,signature)]=a[0].line if definer and not setting else 0
        return
    if matches(a,0,'create','role') or matches(a,0,'alter','role'):
        name=ident(a,2)
        roles=meta.setdefault('roles',{})
        create=kind=='create'
        require(create != (name in roles))
        opt={t.k for t in a[3:]}
        require(not(matches(a,3,'set') or matches(a,3,'reset') or matches(a,3,'rename')))
        by, su, prev_line=roles.get(name,(False,False,0))
        require(not {'bypassrls','nobypassrls'} <= opt and not {'superuser','nosuperuser'} <= opt)
        if 'bypassrls' in opt or 'nobypassrls' in opt:
            by='bypassrls' in opt
        if 'superuser' in opt or 'nosuperuser' in opt:
            su='superuser' in opt
        roles[name]=(by,su,a[0].line if opt.intersection(('bypassrls','superuser','nobypassrls','nosuperuser')) else prev_line)
        return
    if matches(a,0,'create','policy') or matches(a,0,'drop','policy'):
        pol=ident(a,2)
        require(key(a,3)=='on')
        name,i=qualified(a,4)
        require(name in catalog)
        t=catalog[name]
        if kind=='create':
            require(pol not in t.policies and (i==len(a) or key(a,i) in ('as','for','to','using','with')))
            t.policies.add(pol)
        else:
            require(pol in t.policies and i==len(a))
            t.policies.remove(pol)
        return
    if kind in ('grant','revoke'):
        end = next((i for i in range(1,len(a)) if key(a,i)=='on'),-1)
        require(end>1)
        privs=[]
        for priv in split(a[1:end]):
            require(len(priv)==1 or matches(priv,0,'all','privileges') and len(priv)==2)
            p=priv[0].k
            require(p in ('select','insert','update','delete','truncate','references','trigger','maintain','all'))
            privs.extend(('select','insert','update','delete','truncate','references','trigger','maintain') if p=='all' else (p,))
        boundary=next((i for i in range(end+1,len(a)) if key(a,i)==('to' if kind=='grant' else 'from')),-1)
        idx=end+1+(key(a,end+1)=='table')
        require(boundary>idx)
        names=[]
        for elem in split(a[idx:boundary]):
            n,i=qualified(elem,0)
            require(i==len(elem) and n in catalog)
            names.append(n)
        grantees=[]
        for grantee in split(a[boundary+1:]):
            require(len(grantee)==1)
            ident(grantee,0)
            grantees.append(key(grantee,0))
        if 'public' in grantees:
            for n in names:
                for p in privs:
                    if kind=='grant':
                        catalog[n].public_grants[p]=a[0].line
                    else:
                        catalog[n].public_grants.pop(p,None)
        return
    if matches(a,0,'drop','table'):
        n,i=qualified(a,2)
        require(i==len(a) and n in catalog and not related(catalog,n))
        del catalog[n]
        return
    if matches(a,0,'drop','index'):
        n,i=qualified(a,2)
        require(i==len(a))
        candidates=[(t,x) for t in catalog.values() if t.name[0]==n[0] for x in t.indexes if x.name==n[1] and not x.constraint_name]
        require(len(candidates)==1)
        candidates[0][0].indexes.remove(candidates[0][1])
        return
    if matches(a,0,'create','schema'):
        require(len(a)==3)
        ident(a,2)
        return
    if matches(a,0,'comment','on'):
        require(len(a)>=6 and key(a,len(a)-2)=='is')
        return
    if matches(a,0,'set','statement_timeout') or matches(a,0,'set','lock_timeout'):
        return
    if key(a,0) == 'set' and key(a,1) in ('client_encoding','standard_conforming_strings','default_tablespace','default_table_access_method','client_min_messages','xmloption','row_security','check_function_bodies','idle_in_transaction_session_timeout','transaction_timeout'):
        require(len(a)>=4 and key(a,2) in ('=','to'))
        if key(a,1)=='standard_conforming_strings':
            require(key(a,len(a)-1)=='on')
        return
    if matches(a,0,'create','table') or matches(a,0,'create','unlogged','table'):
        i = 2 if key(a,1)=='table' else 3
        name,i = qualified(a,i)
        require(name not in catalog)
        body,i = group(a,i)
        require(i == len(a))
        t = Table(name,a[0].line)
        for part in split(body):
            constraint(t,part)
        catalog[name] = t
    elif matches(a,0,'alter','table'):
        i = 2 + (key(a,2)=='only')
        name,i = qualified(a,i)
        require(name in catalog)
        t = catalog[name]
        actions=list(split(a[i:]))
        require(not any(matches(x,0,'rename','to') for x in actions) or len(actions)==1)
        for action in actions:
            alter(catalog,t,action)
    elif matches(a,0,'create','index') or matches(a,0,'create','unique','index'):
        unique = key(a,1)=='unique'
        i = 3 if unique else 2
        i += key(a,i)=='concurrently'
        idx = ''
        if key(a,i) != 'on':
            idx = ident(a,i)
            i += 1
        require(key(a,i)=='on')
        i += 1
        i += key(a,i)=='only'
        name,i = qualified(a,i)
        require(name in catalog)
        add_index(catalog[name],a,i,idx,unique)
    else:
        raise Invalid()


def parse_ordered(inputs):
    catalog, skips, locations, meta = {}, [], [], {}
    offset = 0
    for name,sql in inputs:
        if '\0' in sql:
            skips.append(('invalid_input',offset+1))
        else:
            try:
                for a in lex(sql):
                    line = a[0].line+offset
                    try:
                        statement(catalog,[replace(t,line=t.line+offset) for t in a] if offset else a,meta)
                    except Invalid:
                        skips.append(('unsupported',line))
                        if len(skips)>=100:
                            break
            except Invalid:
                skips.append(('invalid_input',offset+1))
        length = sql.count('\n')+1
        locations.append((offset+1,offset+length,name))
        offset+=length
        if len(skips)>=100:
            break
    if meta.get('transaction'):
        skips.append(('open_transaction',meta['transaction']))
    if not catalog and not skips and inputs:
        skips.append(('no_tables',None))
    names = set()
    for t in catalog.values():
        for idx in t.indexes:
            if not set(c for c in idx.cols if c is not None) <= t.cols:
                skips.append(('unknown_column',idx.line))
            if idx.name:
                idxname = (t.name[0],idx.name)
                if idxname in names:
                    skips.append(('index_conflict',idx.line))
                names.add(idxname)
        for cs,target,ref,line in t.fks:
            if not set(cs) <= t.cols:
                skips.append(('unknown_column',line))
            if target not in catalog:
                skips.append(('missing_target',line))
            elif ref and not set(ref) <= catalog[target].cols:
                skips.append(('unknown_column',line))
            elif ref and not any(idx.kind=='full' and idx.unique and len(idx.cols)==len(ref) and set(idx.cols)==set(ref)
                                 for idx in catalog[target].indexes):
                skips.append(('missing_target',line))
            elif not ref and len(catalog[target].pk) != len(cs):
                skips.append(('missing_target',line))
    return catalog, skips[:100], locations, meta


def parse(sql):
    c,s,_,_=parse_ordered([('',sql)])
    return c,s
