# Database Doctor Lite · Windows x64

Инструкция для готовящегося выпуска Pro. После публикации выберите архив Windows x64 в [Releases](https://github.com/Allannoo/database-doctor-lite/releases), сравните SHA-256 и распакуйте в новую папку. Автоматический архив Source code не содержит приложения. Откройте PowerShell в распакованной папке.

Instructions for the upcoming release with Pro included. Download the Windows x64 asset from Releases, verify its SHA-256 and extract it to a new folder. The automatic Source code archive does not include the application. Open PowerShell in the extracted folder.

```powershell
.\doctor.cmd --help
.\doctor.cmd schema.sql --diagram --format html --output report.html --lang ru
```

Откройте report.html в браузере. Для повторного запуска выберите новое имя файла. Для английского отчёта замените `ru` на `en`.

Open report.html in your browser. Choose a new output name for each run. Switch to `--lang en` for English.

## MCP · stdio

[Пример JSON для клиентов с mcpServers · JSON configuration example](mcp.example.json). Замените оба пути на свои. Replace both paths before starting the client.

Укажите абсолютный путь к программе и отдельную папку, которую разрешено анализировать. Не передавайте диск целиком. Используйте доверенный клиент. Ответы инструмента могут попасть к поставщику модели.

Set the absolute program path and a dedicated permitted folder. Avoid granting access to an entire drive. Use a trusted client. Your AI provider may receive tool responses.

```powershell
& 'C:\Tools\doctor\doctor.cmd' --mcp --root 'C:\Work\Sample'
```

Команда запускает сервер, который ждёт сообщений от клиента. Закройте клиент для остановки. Чтобы удалить портативную программу, сохраните свои отчёты отдельно и удалите распакованную папку.

The server waits for client messages. Close the client to stop it. To remove the portable application, save reports separately and delete the extracted folder.
