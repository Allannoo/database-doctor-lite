# Database Doctor Lite

Проверяйте DDL PostgreSQL, снимки SQLite и экспортированные планы запросов MySQL.

**Сейчас инструмент бесплатен для использования.** Готовим выпуск для Windows x64 со всеми функциями Pro без оплаты, регистрации и ключа. Существующая версия Free ниже сохраняет прежний набор функций. Если в будущем появятся платные версии, уже полученный бесплатный выпуск продолжит работать.

Inspect PostgreSQL DDL, explore SQLite snapshots and review exported MySQL query plans.

**Currently free to use.** A Windows x64 release with Pro included is in preparation. No account, payment or activation key will be required. The existing Free download below retains its original features. Future pricing changes will not disable a previously downloaded complimentary release.

[Релизы · Releases](https://github.com/Allannoo/database-doctor-lite/releases) · [Инструкции · Quick start](PRO.md) · [Обратная связь · Issues](https://github.com/Allannoo/database-doctor-lite/issues)

## Ранее опубликованная версия Free

Локальная диагностика схем PostgreSQL. Free читает один текстовый файл SQL или DDL и показывает замечания с привязкой к строкам. Исходный SQL не исполняется. Для анализа и проверки файла не нужны сеть, сервер или подписка.

**[Скачать для Windows x64](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-rc.9-free-preview/Database-Doctor-Lite-1.0.0-rc.9-free-preview-windows-x64.zip)** · [SHA-256](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-rc.9-free-preview/Database-Doctor-Lite-1.0.0-rc.9-free-preview-windows-x64.zip.sha256) · [Выпуск rc.9](https://github.com/Allannoo/database-doctor-lite/releases/tag/v1.0.0-rc.9-free-preview)

## Первые шаги

1. Сверьте [контрольную сумму и требования](docs/INSTALL.md). Распакуйте весь ZIP в новую папку. Это предварительная сборка без подписи издателя. Не отключайте защиту Windows.
2. Запустите `DatabaseDoctor.exe`. Выберите пример или откройте свой SQL. Отчёт поддерживает фильтры, поиск, печать и копирование выбранных замечаний.
3. Для вызова из Codex, Claude Desktop, Claude Code или Cursor настройте [локальный MCP](docs/MCP.md) с отдельной разрешённой папкой. Доступ к модели контролирует ваш клиент.

Free проверяет явные первичные ключи, покрытие внешних ключей индексами, расхождения типов и повторные простые индексы. Поддерживается часть грамматики PostgreSQL. Статус `incomplete` означает, что часть входа не удалось проверить. Успешная проверка не гарантирует корректности миграции. Не передавайте реальные дампы и секреты в публичные обсуждения.

[Сравнение Free и Pro](docs/PRO.md) · [Совместимость](docs/COMPATIBILITY.md) · [Конфиденциальность](SUPPORT.md) · [Лицензия Free](LICENSE) · [Компоненты](THIRD_PARTY_NOTICES.md)

## Free · Windows and source

Download the Windows x64 ZIP above, check its SHA-256, extract everything into a new folder and launch `DatabaseDoctor.exe`. The preview is unsigned. Windows needs .NET Framework 4.x and Visual C++ v14 x64. No separate Python installation is needed for the ZIP. GitHub's “Download ZIP” supplies the source tree only.

The CLI supports JSON, HTML, Markdown and SARIF. Use Python 3.10+ for the source CLI. Run the following in the Free repository root. Each output file must be new.

```powershell
python -B src/doctor.py examples/demo.sql --lang en --format html --output doctor-report.html
python -B src/doctor.py examples/clean.sql --lang ru --fail-on warning
python -B -m unittest discover -s tests -v
```

With the extracted Windows package, substitute `.\runtime\python.exe -B -E -s .\app\doctor.py` and use `.\app\examples\demo.sql`. Exit 0 means no requested threshold was reached, 1 means findings met the selected threshold, and 2 means incomplete analysis or an error. Read [MCP setup](docs/MCP.md) and [Pro availability](docs/PRO.md) before integrating. The app does not execute the SQL or automatically submit it to a model.
