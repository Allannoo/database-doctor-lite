# Database Doctor Lite · Windows x64

## Установка · Setup

1. Скачайте `doctor-free-pro-windows-x64.zip` и `doctor-free-pro-windows-x64.zip.sha256` в [Releases](https://github.com/Allannoo/database-doctor-lite/releases/tag/v1.0.0-free-pro.1). Автоматический архив Source code не содержит готовой программы.
2. Выполните в PowerShell в папке загрузки команду ниже. Сравните результат с SHA-256 издателя. При несовпадении не запускайте программу.
3. Распакуйте весь архив в новую папку. Устанавливать Python отдельно для запуска программы не требуется.

1. Download `doctor-free-pro-windows-x64.zip` and `doctor-free-pro-windows-x64.zip.sha256` from [Releases](https://github.com/Allannoo/database-doctor-lite/releases/tag/v1.0.0-free-pro.1). The automatic Source code archive does not include the application.
2. Run the command below in PowerShell in the download folder. Compare with the published SHA-256 value. Stop if they differ.
3. Extract the entire ZIP into a new directory. A separate Python installation is unnecessary for running the application.

```powershell
Get-FileHash -Algorithm SHA256 .\doctor-free-pro-windows-x64.zip
```

Если Windows сообщает об отсутствии `VCRUNTIME140.dll`, установите [Microsoft Visual C++ Redistributable x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170). Не загружайте отдельные DLL и не отключайте защиту Windows.

If Windows reports a missing `VCRUNTIME140.dll`, install [Microsoft Visual C++ Redistributable x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170). Avoid standalone DLL downloads and leave Windows protection enabled.

## Проверка запуска · Verify installation

Откройте PowerShell в распакованной папке. Ожидается редакция `pro` и статус `free_pro`.

Open PowerShell in the extracted folder. Look for edition `pro` and status `free_pro`.

```powershell
.\doctor.cmd --help
.\doctor.cmd --version
.\doctor.cmd license show
```

Для оконного режима запустите `Start.cmd`.

For the desktop interface, run `Start.cmd`.

Первый отчёт на русском · First report in Russian

```powershell
.\doctor.cmd schema.sql --diagram --format html --output report.html --lang ru
```

Откройте `report.html` в браузере. Для повторного запуска используйте другое имя файла.

Open `report.html` in a browser. Use `--lang en` for English and pick a new filename each time.

## MCP · stdio

[Пример JSON для клиентов с mcpServers · JSON configuration example](mcp.example.json). Замените оба пути на свои. Replace both paths before starting the client.

Укажите абсолютный путь к программе и отдельную папку, которую разрешено анализировать. Не передавайте диск целиком. Используйте доверенный клиент. Ответы инструмента могут попасть к поставщику модели.

Set the absolute program path and a dedicated permitted folder. Avoid granting access to an entire drive. Use a trusted client. Your AI provider may receive tool responses.

```powershell
& 'C:\Tools\doctor\doctor.cmd' --mcp --root 'C:\Work\Sample'
```

Команда запускает сервер, который ждёт сообщений от клиента. Закройте клиент для остановки. Чтобы удалить портативную программу, сохраните свои отчёты отдельно и удалите распакованную папку.

The server waits for client messages. Close the client to stop it. To remove the portable application, save reports separately and delete the extracted folder.

## Обновление · Updating

Закройте приложение и остановите клиент MCP. Сохраните отчёты за пределами папки установки. Проверьте сумму нового архива, распакуйте его отдельно и обновите пути в клиенте. Запустите проверку версии и первый отчёт перед удалением старой папки.

Close the application and MCP client. Keep your reports outside the installation directory. Verify and extract the new package into its own folder, then update the client paths. Check the edition and run a report before removing the old folder.
