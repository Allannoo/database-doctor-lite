"""Static rules. Absence-based checks require a complete supported input."""
from ddl import parse_ordered, display, fmt

RULES = {
 'PK001': ('warning',
  ('Не найден первичный ключ','Нет явного ключа для однозначной идентификации строк.','Проверьте назначение таблицы и выберите стабильный ключ, если он необходим.'),
  ('Primary key not found','No explicit primary key identifies individual rows.','Check whether this table needs a stable key before changing the schema.')),
 'FK001': ('warning',
  ('Нет подходящего индекса на стороне внешнего ключа','Изменение родительской строки может потребовать просмотра дочерней таблицы.','Сверьте объём и нагрузку. На тестовой копии оцените B-tree с полями связи в начале.'),
  ('No supporting foreign-key index','Changes to the parent can require scanning the child table.','Check workload and size. Evaluate a B-tree starting with the referencing columns on a test copy.')),
 'FK002': ('review',
  ('Найден только частичный индекс','Предикат может исключать часть строк внешнего ключа. Общее покрытие не доказано.','Сопоставьте предикат с запросом проверки связи и проверьте реальный план на тестовых данных.'),
  ('Only a partial index was found','The predicate may exclude referencing rows. General coverage is not established.','Compare the predicate with the FK lookup and check the actual plan on test data.')),
 'IX001': ('review',
  ('Возможный дубль индекса','Совпадают простые ключи B-tree. Обслуживание обеих структур может увеличивать стоимость записи.','Проверьте свойства, зависимости и статистику обоих индексов. Не удаляйте их по этому отчёту.'),
  ('Possible duplicate index','Simple B-tree keys match. Maintaining both structures may add write overhead.','Review properties, dependencies and usage before any action. Never drop an index from this report alone.'))
}
RULES.update({
  'FK003': ('review',('Различаются типы сторон внешнего ключа','Типы в DDL не совпадают; PostgreSQL может допускать совместимые типы.','Сверьте совместимость, диапазоны и ожидаемые преобразования.'),
                             ('Foreign-key column types differ','DDL types differ; PostgreSQL may allow compatible types.','Review compatibility, ranges and expected coercions.')),
  'IX002': ('review',('Перекрытие префиксов индексов','Ключ короткого простого B-tree совпадает с началом другого. Это не доказательство избыточности.','Сравните статистику, планы и ограничения; ничего не удаляйте автоматически.'),
                             ('Index prefixes overlap','The shorter simple B-tree keys match the start of another. This does not establish redundancy.','Compare statistics, plans and constraints; do not remove either automatically.')),
  'AC001': ('review',('Выданы права PUBLIC','На таблицу явно выданы права всем ролям. Дополнительные ограничения могут влиять на реальный доступ.','Сверьте выдачу прав с моделью доступа и политиками RLS.'),
                             ('Privileges granted to PUBLIC','The DDL explicitly grants permissions to every role. Other controls can affect access in practice.','Review intended privileges and row-security policies.')),
  'AC002': ('review',('RLS включена, локальные политики не найдены','Без применимой политики обычные роли по умолчанию не видят строки. Владелец и специальные роли могут отличаться.','Сверьте полноту файла и ожидаемые роли перед изменениями.'),
                             ('RLS enabled, no local policies found','Ordinary roles default to denial without an applicable policy. Owners and special roles can behave differently.','Confirm input completeness and intended access before making changes.')),
  'AC004': ('review',('Для SECURITY DEFINER не задан локальный search_path','В DDL не видна настройка search_path для этой функции.','Проверьте схему и необходимые разрешения, если функция выполняется с правами владельца.'),
                             ('SECURITY DEFINER has no local search_path override','No function-level search_path setting appears in the supplied DDL.','Review intended schema and privileges for this owner-executed function.')),
  'AC005': ('review',('Указан старый режим хеширования паролей','В переданном SQL видна настройка password_encryption=md5, а не фактические параметры сервера.','Проверьте совместимость клиентов и политику хранения хешей.'),
                             ('Legacy password hashing setting','The supplied SQL selects password_encryption=md5; this does not establish server settings.','Review client compatibility and the credential storage policy.')),
  'AC003': ('review',('Роль может обходить RLS','Роль помечена BYPASSRLS или SUPERUSER в DDL.','Убедитесь, что приложение использует минимально привилегированную роль.'),
                             ('Role can bypass RLS','The role has BYPASSRLS or SUPERUSER in the DDL.','Make sure the application uses a least-privilege role.')),
})
SKIPS = {
 'unsupported': ('Команда или синтаксис вне поддерживаемого набора.','Unsupported statement or syntax.'),
 'invalid_input': ('Некорректный или оборванный ввод, либо превышение лимита.','Malformed or truncated input, or limit exceeded.'),
 'no_tables': ('Не найдено определений таблиц.','No table definitions found.'),
 'unknown_column': ('Не найдены столбцы, указанные в ограничении или индексе.','Columns in a constraint or index could not be resolved.'),
 'index_conflict': ('Имя индекса встречается повторно.','Duplicate index name.'),
 'missing_target': ('Не удалось подтвердить целевую таблицу или ключ.','The referenced table or key could not be resolved.'),
 'open_transaction': ('Не завершена транзакция миграции.','A migration transaction is not closed.'),
 'source_incomplete': ('Источник отмечен как неполный.','Source is marked incomplete.'),
 'bad_source': ('Формат источника не поддержан или повреждён.','The source format is unsupported or invalid.'),
 'work_limit': ('Превышен лимит сравнений.','Comparison limit exceeded.')
}


def analyze(sql,lang='ru'):
    return analyze_sources([{'kind':'sql','name':'','text':sql}],lang)


def analyze_sources(sources,lang='ru'):
    if len(sources) != 1:
        raise ValueError('Free accepts exactly one SQL source.')
    en = int(lang=='en')
    valid=[]
    bad=[]
    total=0
    for i,src in enumerate(sources):
        if i>=100:
            bad.append(('',None,'work_limit'))
            break
        if not isinstance(src,dict):
            bad.append(('',None,'bad_source'))
            continue
        name=src.get('name','')
        name=name if isinstance(name,str) and name.isprintable() and len(name)<=512 else ''
        kind,body=src.get('kind'),src.get('text')
        if kind != 'sql' or not isinstance(body,str):
            bad.append((name,None,'bad_source'))
            continue
        try:
            total+=len(body.encode('utf-8'))
        except UnicodeError:
            bad.append((name,None,'bad_source'))
            continue
        if total>32*1024*1024:
            bad.append((name,None,'work_limit'))
            break
        valid.append((kind,name,body.replace('\r\n','\n').replace('\r','\n'),bool(src.get('partial'))))
    sql_sources=[(name,body) for kind,name,body,_ in valid if kind=='sql']
    catalog,skips,locations,meta = parse_ordered(sql_sources)
    ddl_partial=[(name,None,'source_incomplete') for kind,name,_,p in valid if kind=='sql' and p]
    def where(n):
        for first,last,name in locations:
            if n is not None and first<=n<=last:
                return name,n-first+1
        return '',n

    findings,coverage = [],[]
    limitation = ('Только предоставленный DDL. Не проверены реальные данные, статистика и планы.',
                  'Supplied DDL only. Actual data, statistics and execution plans were not inspected.')[en]
    if sum(len(t.indexes)*len(t.fks) for t in catalog.values()) > 500000:
        skips.append(('work_limit',None))
    if sum(len(t.indexes)**2 for t in catalog.values()) > 500000:
        skips.append(('work_limit',None))
    if not (skips or ddl_partial or bad):
        for t in catalog.values():
            obj = '.'.join(map(display,t.name))
            def report(rule,line,evidence):
                sev,ru,english = RULES[rule]
                title,reason,tip = english if en else ru
                name,line = where(line)
                findings.append(dict(rule=rule,title=title,severity=sev,table=obj,line=line,file=name,
                    evidence=evidence,reason=reason,recommendation=tip,source='ddl',
                    confidence='high' if rule in ('PK001','FK001') else 'medium',limitations=limitation))
            if not t.pk:
                report('PK001',t.line,'PRIMARY KEY: 0')
            if t.rls and not t.policies:
                report('AC002',t.rls_line,'ENABLE ROW LEVEL SECURITY • POLICY: 0')
            if t.public_grants:
                report('AC001',max(t.public_grants.values()),'PUBLIC: '+fmt(sorted(t.public_grants)))
            for cols,target,ref,line in t.fks:
                parent=catalog[target]
                for childcol,parentcol in zip(cols,ref or parent.pk):
                    ltype,rtype=t.column_types.get(childcol),parent.column_types.get(parentcol)
                    if ltype and rtype and ltype!=rtype:
                        report('FK003',line,display(childcol)+' '+ltype+' → '+display(parentcol)+' '+rtype)
                n = len(cols)
                wanted = set(cols)
                candidates = [i for i in t.indexes if len(i.cols)>=n and set(i.cols[:n]) == wanted]
                found = next((i for i in candidates if i.kind=='full'),None)
                if found is None:
                    found = next((i for i in candidates if i.kind=='nonnull'),None)
                if found is None and candidates:
                    found = candidates[0]
                status = found.kind if found else 'missing'
                fk = '('+fmt(cols)+') → '+'.'.join(map(display,target))
                fkfile,fkline=where(line)
                ixfile,ixline=where(found.line) if found else ('',None)
                evidence = fk + (' • B-tree: '+f'{ixfile}:{ixline}' if found and ixfile else
                                 ' • B-tree L'+str(ixline) if found else ' • B-tree: 0')
                coverage.append(dict(table=obj,line=fkline,file=fkfile,columns=list(cols),status=status,
                                     index_line=ixline,index_file=ixfile))
                if status in ('missing','partial'):
                    report('FK001' if status=='missing' else 'FK002',line,evidence)
            seen = {}
            unnamed = {}
            def index_label(ix):
                if ix.name:
                    return display(ix.name)
                file,n = where(ix.line)
                label = 'unnamed' if en else 'без имени'
                location = f'{file}:{n}' if file else f'L{n}'
                return f'[{label} #{unnamed[id(ix)]}, {location}]'
            for ix in t.indexes:
                if not ix.duplicate_eligible:
                    continue
                if not ix.name:
                    unnamed[id(ix)] = len(unnamed)+1
                prev = seen.setdefault(ix.cols,ix)
                if prev is not ix:
                    report('IX001',ix.line,'B-tree ('+fmt(ix.cols)+'): '+index_label(prev)+' / '+index_label(ix))
            simple=list(seen.values())
            for ix in simple:
                sup=next((x for x in simple if len(x.cols)>len(ix.cols) and x.cols[:len(ix.cols)]==ix.cols),None)
                if sup:
                    report('IX002',ix.line,index_label(ix)+' ('+fmt(ix.cols)+') ⊆ '+index_label(sup)+' ('+fmt(sup.cols)+')')
        def acl(rule,obj,line,evidence):
            sev,ru,english=RULES[rule]
            title,reason,tip=english if en else ru
            name,line=where(line)
            findings.append(dict(rule=rule,title=title,severity=sev,table=obj,line=line,file=name,
                evidence=evidence,reason=reason,recommendation=tip,source='ddl',confidence='high',limitations=limitation))
        for role,(bypass,superuser,line) in meta.get('roles',{}).items():
            if bypass or superuser:
                acl('AC003',display(role),line,'SUPERUSER' if superuser else 'BYPASSRLS')
        for (function,_),line in meta.get('functions',{}).items():
            if line:
                acl('AC004','.'.join(map(display,function)),line,'SECURITY DEFINER')
        if meta.get('legacy_auth_line'):
            acl('AC005','PostgreSQL',meta['legacy_auth_line'],'password_encryption: MD5')
    if not valid and not bad:
        bad.append(('',None,'bad_source'))
    skiprows=[(*where(n),k) for k,n in skips]+ddl_partial+bad
    findings.sort(key=lambda f:(f['severity']!='warning',f.get('file',''),f['line'] is None,f['line'] or 0,f['rule']))
    return dict(tool='Database Doctor Lite',version='0.1.0',edition='Free',language=lang,
        status='incomplete' if skiprows else 'complete',
        scope='static-ddl', limitations=limitation,
        sources=[{'kind':k,'name':n,'partial':p} for k,n,_,p in valid],
        summary=dict(tables=len(catalog),foreign_keys=sum(len(t.fks) for t in catalog.values()),
                     findings=len(findings),warnings=sum(f['severity']=='warning' for f in findings)),
        findings=findings,coverage=coverage,
        skipped=[dict(code=k,line=n,file=name,message=SKIPS[k][en]) for name,n,k in skiprows[:100]])
