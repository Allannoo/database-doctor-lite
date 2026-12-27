# Database Doctor Lite · v1.0.0-free-pro.2

**Windows 10/11 x64 · Pro бесплатно / Free Pro**

[**Установщик / Installer**](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64-setup.exe) · [SHA-256](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64-setup.exe.sha256) · [**Portable ZIP**](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64.zip) · [SHA-256](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64.zip.sha256)

### Что нового

Проверьте структуру PostgreSQL до запуска миграций. Свяжите замечания с таблицами и строками SQL, изучите связи и найдите индексы, которые стоит пересмотреть. Можно также передать снимок SQLite или экспортированный план MySQL.

- Установщик для текущего пользователя и переносная ZIP-версия. Запустите `Start.exe` для открытия окна.
- Диагностика `--check` для агентов и интерактивная проверка `--prepare`. Установка Visual C++ только с вашего согласия.
- Проверка обновлений через GitHub при запуске окна не чаще раза в сутки. Новую версию вы устанавливаете сами. Для отключения выполните `.\Update.exe --disable`.
- Для MCP используйте новый [пример конфигурации](https://github.com/Allannoo/database-doctor-lite/blob/v1.0.0-free-pro.2/mcp.example.json) с путём к `Start.exe`.

Перед запуском сверьте SHA-256 выбранного файла. Установщик без подписи издателя. Нужен .NET Framework 4.7.2+. Python входит в комплект. Все функции Pro этой версии доступны без подписки и ключа.

### What's new

Review PostgreSQL tables, relationships and indexes before applying a migration. Follow findings to the SQL that triggered them. SQLite snapshots and exported MySQL plans are also supported.

- Choose a per-user installer or portable ZIP. Run `Start.exe` to open the desktop interface.
- Use `--check` for local JSON diagnostics or `--prepare` for interactive checks. Visual C++ installation requires your consent.
- The desktop launcher checks GitHub for updates at most once a day. You install updates manually. To opt out, run `.\Update.exe --disable`.
- Use the new [MCP configuration](https://github.com/Allannoo/database-doctor-lite/blob/v1.0.0-free-pro.2/mcp.example.json) with the path to `Start.exe`.

Verify the SHA-256 digest before running the installer or extracting the ZIP. The installer is unsigned. Requires .NET Framework 4.7.2+. Python is bundled. All Pro features in this version are included without a subscription or activation key.

[Установка / Setup](https://github.com/Allannoo/database-doctor-lite/blob/v1.0.0-free-pro.2/PRO.md) · [Пример / Example](https://github.com/Allannoo/database-doctor-lite/tree/v1.0.0-free-pro.2/walkthrough) · [MCP](https://github.com/Allannoo/database-doctor-lite/blob/v1.0.0-free-pro.2/mcp.example.json)
