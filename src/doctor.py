"""Database Doctor Lite / Free preview. All SQL is data, never executed."""
import argparse
import json
from pathlib import Path
import sys
from ddl import MAX_BYTES
from rules import analyze_sources

VERSION = '1.0.0-rc.6'


def main(argv=None):
    cli = argparse.ArgumentParser(description='Database Doctor Lite | Offline PostgreSQL DDL')
    cli.add_argument('file',help='UTF-8 SQL file')
    cli.add_argument('--lang',choices=['ru','en'],default='ru')
    cli.add_argument('--format',choices=['json','html','markdown','sarif'],default='json')
    cli.add_argument('-o','--output',type=Path,help='new file, never overwrite')
    cli.add_argument('--fail-on',choices=['never','review','warning'],default='never')
    cli.add_argument('--version',action='version',version='Database Doctor Lite Free source '+VERSION)
    args = cli.parse_args(argv)
    en = args.lang == 'en'
    path = Path(args.file)
    try:
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in ('.sql','.ddl'):
            raise ValueError()
        with path.open('rb') as src:
            data = src.read(MAX_BYTES+1)
        if len(data)>MAX_BYTES:
            raise ValueError()
        sql = data.decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n')
    except (OSError,ValueError):
        print('Cannot read input: expected a UTF-8 .sql or .ddl file up to 16 MiB.' if en else
              'Ошибка чтения: нужен файл .sql или .ddl в UTF-8 до 16 МиБ.',file=sys.stderr)
        return 2
    r = analyze_sources([{'kind':'sql','name':path.name,'text':sql}],args.lang)
    r['version'] = VERSION
    if args.format == 'json':
        out = json.dumps(r,ensure_ascii=False,indent=2)
    else:
        from reports import render
        out = render(r,args.format,path.name)
    try:
        if args.output:
            if args.output.suffix.lower() not in {'html':('.html','.htm'),'markdown':('.md',),'sarif':('.sarif','.json'),'json':('.json',)}[args.format]:
                raise ValueError()
            with args.output.open('x',encoding='utf-8',newline='\n') as dst:
                dst.write(out+'\n')
        else:
            sys.stdout.buffer.write((out+'\n').encode('utf-8'))
    except (OSError,ValueError):
        print('Cannot write: use a new report filename with matching extension.' if en else
              'Не удалось записать: нужен новый файл с расширением формата отчёта.',file=sys.stderr)
        return 2
    if r['skipped']:
        return 2
    return int(bool(r['findings'] and (args.fail_on=='review' or
                (args.fail_on=='warning' and r['summary']['warnings']))))


if __name__ == '__main__':
    sys.exit(main())
