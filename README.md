# Database Doctor Lite

Локальная диагностика схемы базы данных. Free анализирует один текстовый файл PostgreSQL SQL/DDL. Pro добавляет миграции, планы, статистику и поддерживаемые источники метаданных. Возможности у разных движков отличаются: [совместимость](docs/COMPATIBILITY.md).

## Загрузка

Официальный Windows x64 ZIP будет доступен во вкладке **Releases** только после утверждения издателя и первого выпуска. Эта страница пока подготовлена локально; ссылка на скачивание не объявлена.

После выхода стабильной версии: скачай ZIP и его SHA-256 со страницы одного релиза, [проверь издателя и контрольную сумму](docs/INSTALL.md), полностью распакуй архив и открой `DatabaseDoctor.exe`. Для первого знакомства выбери демонстрацию из комплекта. Для локального SQL не нужна работающая база.

- [Установка и обновления](docs/INSTALL.md)
- [Поддерживаемые источники и ограничения](docs/COMPATIBILITY.md)
- [Как безопасно сообщить о проблеме](SUPPORT.md)

## Запуск исходников Free / Run the Free source

Для запуска исходников нужен Python 3.10 или новее. Из папки репозитория выполни команды ниже и открой doctor-report.html. Windows ZIP с привычным окном программы пока не опубликован.

This repo includes the single-file PostgreSQL SQL/DDL analyzer, offline report
renderer, tests and synthetic schemas. The source preview is a command-line
tool. It needs Python 3.10+ and uses only the standard library. Run from the
repository root:

```powershell
python -B src/doctor.py examples/demo.sql --lang en --format html --output doctor-report.html
python -B -m unittest discover -s tests -v
```

Open `doctor-report.html` in your browser. The analyzer reads the SQL as text
and does not connect to a database. Choose a new output file on each run.
The source preview is independent of payment and does not include Pro adapters,
license issuance, payment code, production databases, or third-party project data.
It is not the Windows ZIP or a paid distribution.

## English

Database Doctor Lite is a local database diagnostics tool. Free reads one PostgreSQL SQL/DDL file. Pro adds advanced inputs and read-only metadata adapters; support differs by engine. Download from the official Releases tab once a stable signed Windows x64 release is approved. Verify its publisher and SHA-256, extract the full archive, and open `DatabaseDoctor.exe`.

This repository is for official downloads and help. Application source code, private builds and test license materials do not belong here.
