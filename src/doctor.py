"""Database Doctor Lite / Free preview. All SQL is data, never executed."""
import argparse
import json
from pathlib import Path
import sys
from ddl import MAX_BYTES
from rules import analyze_sources

VERSION = '1.0.0-rc.9'


def reparse(path):
    if path.is_symlink() or getattr(path, 'is_junction', lambda: False)():
        return True
    return bool(getattr(path.lstat(), 'st_file_attributes', 0) & 0x400)


def read_sql(path, limit=MAX_BYTES):
    if path.suffix.lower() not in ('.sql', '.ddl') or reparse(path) or not path.is_file():
        raise ValueError()
    with path.open('rb') as src:
        data = src.read(limit + 1)
    if len(data) > limit:
        raise ValueError()
    return data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')


def main(argv=None):
    cli = argparse.ArgumentParser(description='Database Doctor Lite | Offline PostgreSQL DDL')
    cli.add_argument('file',nargs='?',help='UTF-8 SQL file')
    cli.add_argument('--mcp', action='store_true', help='start a local MCP stdio server')
    cli.add_argument('--root', type=Path, help='permitted directory for MCP inputs')
    cli.add_argument('--lang',choices=['ru','en'],default='ru')
    cli.add_argument('--format',choices=['json','html','markdown','sarif'],default='json')
    cli.add_argument('-o','--output',type=Path,help='new file, never overwrite')
    cli.add_argument('--fail-on',choices=['never','review','warning'],default='never')
    cli.add_argument('--version',action='version',version='Database Doctor Lite Free source '+VERSION)
    args = cli.parse_args(argv)
    en = args.lang == 'en'
    if args.mcp:
        if not args.root or args.file or args.output:
            cli.error('Use --mcp --root PATH without file or output.' if en else
                      'Укажите --mcp --root ПАПКА без входного файла и экспорта.')
        from doctor_mcp import serve
        return serve(args.root)
    if args.root or not args.file:
        cli.error('Select a SQL file, or use --mcp --root PATH.' if en else
                  'Укажите SQL-файл или --mcp --root ПАПКА.')
    path = Path(args.file)
    try:
        sql = read_sql(path)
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
