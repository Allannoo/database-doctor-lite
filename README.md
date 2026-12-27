# Database Doctor Lite

**Windows 10/11 x64** · **Pro бесплатно / Free Pro** · GUI · CLI · MCP

[**Установщик / Installer**](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64-setup.exe) · [SHA-256](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64-setup.exe.sha256) · [**Portable ZIP**](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64.zip) · [SHA-256](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64.zip.sha256)

[v1.0.0-free-pro.2](https://github.com/Allannoo/database-doctor-lite/releases/tag/v1.0.0-free-pro.2) · [Установка / Setup](PRO.md) · [MCP](mcp.example.json) · [Что нового / Release notes](RELEASE.md)

Проверьте структуру PostgreSQL до запуска миграций. Свяжите замечания с таблицами и строками SQL, изучите связи и найдите индексы, которые стоит пересмотреть. Можно также передать снимок SQLite или экспортированный план MySQL.

Review PostgreSQL tables, relationships and indexes before applying a migration. Follow findings to the SQL that triggered them. SQLite snapshots and exported MySQL plans are also supported.

![Database Doctor Lite · Отчёт по примеру / Example report](walkthrough/preview-ru.png)

[English screenshot](walkthrough/preview-en.png) · [Отчёт на русском](walkthrough/report-ru.html) · [English report](walkthrough/report-en.html) · [Файлы примера / Sample inputs](walkthrough/)

## Условия использования · Availability

**Сейчас инструмент бесплатен для использования.** В этом выпуске Pro включена без регистрации, подписки или ключа. Если появятся платные версии, этот выпуск сохранит доступ к Pro. Условия использования приведены в `LICENSE.txt`.

**Currently free to use.** This release includes Pro without registration, a subscription or a key. Future paid versions will not disable Pro in this build. See `LICENSE.txt` for usage terms.

## Первые шаги · Quick start

1. Сверьте SHA-256 и запустите установщик или распакуйте ZIP в новую папку. Нужен .NET Framework 4.7.2 или новее. Python включён.
2. Откройте `Database Doctor Lite` через меню «Пуск» или запустите `Start.exe`. При необходимости программа предложит установить Microsoft Visual C++ x64 с вашего согласия.
3. Для первого отчёта откройте PowerShell в папке программы и выполните команду ниже. Она использует файлы из комплекта.

1. Check SHA-256 and run the installer or extract the ZIP to a fresh folder. Requires .NET Framework 4.7.2 or later. Python is bundled.
2. Use the Start menu shortcut or run `Start.exe`. If Microsoft Visual C++ x64 is needed, the launcher asks before installing it.
3. For a first report, open PowerShell in the application folder. Run the command below with `--lang en` for English. It uses bundled inputs.

```powershell
.\doctor.cmd schema.sql --diagram --format html --output report.html --lang ru
```

Откройте `report.html` в браузере. Для повторного запуска укажите новое имя файла.

Open `report.html` in a browser. Use a new filename on each run.

### Для агентов · For agents

`.\Start.exe --check` выводит JSON локально. При обычном запуске окна программа проверяет GitHub не чаще раза в сутки. Установка обновлений остаётся за вами. Для отключения проверки выполните `.\Update.exe --disable`. CLI и MCP работают без автоматической проверки.

`.\Start.exe --check` returns local JSON. The desktop launcher checks GitHub at most once a day. You choose whether to install updates. Run `.\Update.exe --disable` to opt out. CLI and MCP skip automatic checks.

## Разбор примера · Walkthrough

В схеме заказов три таблицы. В отчёте четыре замечания, включая отсутствующий первичный ключ у order_items и повторный индекс по дате. Нагрузка и реальные данные не измерялись.

The three-table order schema produces four findings, including a missing primary key on order_items and a repeated date index. No workload or production data was measured.

Для воспроизведения скачайте [папку примера](walkthrough/). Откройте в ней PowerShell и замените путь к программе на свой. Полные HTML-отчёты можно скачать и открыть локально.

To reproduce the screenshots, download [the sample files](walkthrough/) and open PowerShell in that folder. Adjust the tool path for your installation. Download the HTML files to view the interactive reports locally.

```powershell
& 'C:\Tools\doctor\doctor.cmd' orders.sql --diagram --format html --output review.html --lang en
```

## Обратная связь · Feedback

[Сообщить о проблеме / Open an issue](https://github.com/Allannoo/database-doctor-lite/issues). Укажите версию программы, версию Windows и шаги для воспроизведения. Прикладывайте только синтетические данные. Не отправляйте токены, исходный код закрытых проектов или реальные отчёты.

Include the app version, Windows version and reproduction steps. Use synthetic data only. Keep credentials, private code and production reports out of issues.

<details>
<summary>Архивная версия Free · Previous Free edition (rc.9)</summary>

## Ранее опубликованная версия Free

Локальная диагностика схем PostgreSQL. Free читает один текстовый файл SQL или DDL и показывает замечания с привязкой к строкам. Исходный SQL не исполняется. Для анализа и проверки файла не нужны сеть, сервер или подписка.

**[Архив Free для Windows x64](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-rc.9-free-preview/Database-Doctor-Lite-1.0.0-rc.9-free-preview-windows-x64.zip)** · [SHA-256](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-rc.9-free-preview/Database-Doctor-Lite-1.0.0-rc.9-free-preview-windows-x64.zip.sha256) · [Выпуск rc.9](https://github.com/Allannoo/database-doctor-lite/releases/tag/v1.0.0-rc.9-free-preview)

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

</details>
