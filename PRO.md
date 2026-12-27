# Database Doctor Lite · v1.0.0-free-pro.2

Windows 10/11 x64 · .NET Framework 4.7.2+ · [GitHub Releases](https://github.com/Allannoo/database-doctor-lite/releases/tag/v1.0.0-free-pro.2)

## Установка · Setup

| Вариант · Package | Файл · File | Контрольная сумма · Digest |
|---|---|---|
| Установка для текущего пользователя · Per-user installer | [doctor-free-pro-windows-x64-setup.exe](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64-setup.exe) | [SHA-256](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64-setup.exe.sha256) |
| Переносная версия · Portable | [doctor-free-pro-windows-x64.zip](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64.zip) | [SHA-256](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-free-pro.2/doctor-free-pro-windows-x64.zip.sha256) |

Скачайте один файл и его `.sha256`. Откройте PowerShell в папке загрузки и выполните строку для выбранного файла. Сравните результат с первым значением из `.sha256`. При несовпадении остановитесь. Установщик и программа без цифровой подписи издателя. Не отключайте защиту Windows.

Download one package and its `.sha256`. In the download folder, run the matching PowerShell command and compare the hash with the first value in the checksum file. Stop if they differ. The installer and app are unsigned. Keep Windows protections enabled.

```powershell
Get-FileHash -Algorithm SHA256 .\doctor-free-pro-windows-x64-setup.exe
Get-FileHash -Algorithm SHA256 .\doctor-free-pro-windows-x64.zip
```

- **EXE.** Запустите установщик, выберите язык и следуйте подсказкам. Программа появится в меню «Пуск». Папка установки — `%LOCALAPPDATA%\Programs\Allannoo\doctor`.
- **ZIP.** Распакуйте весь архив в новую папку и откройте `Start.exe`. Архив Source code на GitHub не содержит готовой программы.
- **EXE.** Run the installer, choose a language and follow the prompts. Use the Start menu shortcut. The default folder is `%LOCALAPPDATA%\Programs\Allannoo\doctor`.
- **ZIP.** Extract the whole archive into a new folder and run `Start.exe`. The automatic GitHub Source code archive does not include the application.

## Диагностика · Diagnostics

Откройте PowerShell в папке программы. Отдельная установка Python не нужна. Команда `--check` проверяет среду локально и возвращает JSON без диалогов. Если обязательный компонент недоступен, выполните `--prepare` вручную. При необходимости программа предложит загрузить [Visual C++ Redistributable x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170). Установка требует согласия и проверки подписи Microsoft. Windows может запросить права администратора. Не скачивайте отдельные DLL.

Open PowerShell in the application folder. Python is included. `--check` runs a local check and returns JSON without dialogs. If a required component is unavailable, run `--prepare` interactively. The launcher can offer the Microsoft Visual C++ Redistributable x64 download. Installation requires consent and Microsoft signature verification. Windows may ask for administrator approval. Avoid standalone DLL downloads.

```powershell
.\Start.exe --check
```

```powershell
.\Start.exe --prepare
```

Язык окна · Desktop language

```powershell
.\Start.exe --lang ru
.\Start.exe --lang en
```

## Первый отчёт · First report

Ожидаются редакция `pro` и статус `free_pro`. Команда отчёта использует файлы из комплекта.

Look for edition `pro` and status `free_pro`. The report command uses bundled inputs.

```powershell
.\doctor.cmd --help
.\doctor.cmd --version
.\doctor.cmd license show
```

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
& 'C:\Tools\doctor\Start.exe' --cli --mcp --root 'C:\Work\Sample'
```

В примере `C:\Tools` — условная папка. В конфигурации укажите фактический путь к `Start.exe` и папку проекта. Сервер ожидает сообщения клиента по stdio. Закройте клиент для остановки. Режимы CLI и MCP не проверяют обновления автоматически.

Replace the sample `C:\Tools` path with the actual location of `Start.exe` and set your project folder. The server waits for client messages over stdio. Close the client to stop it. CLI and MCP skip automatic update checks.

## Обновление и удаление · Updates and removal

При обычном запуске окна программа обращается к ленте релизов GitHub не чаще раза в сутки, включая предварительные выпуски Free Pro. Если доступна новая версия, можно открыть страницу релиза. Установка выполняется вручную. Отсутствие сети не мешает запуску. Настройка действует для этого инструмента и текущего пользователя.

The desktop launcher checks the GitHub release feed at most once a day, including Free Pro prereleases. When an update is available, you can open the release page and install it yourself. Offline launch still works. The preference applies to this tool and Windows user.

| Команда · Command | Назначение · Purpose |
|---|---|
| `.\Start.exe --update` | Проверить вручную · Check manually |
| `.\Update.exe --json` | Запрос к GitHub с ответом JSON · Query GitHub and return JSON |
| `.\Update.exe --disable` | Выключить автопроверку · Disable automatic checks |
| `.\Update.exe --enable` | Включить автопроверку · Enable automatic checks |

Перед сменой версии закройте приложение и клиент MCP. Храните отчёты отдельно. После обновления проверьте `--version`, обновите пути MCP при необходимости и создайте первый отчёт.

Close the app and MCP client before upgrading. Keep reports elsewhere. Check `--version`, adjust MCP paths if needed and generate a report after upgrading.

- **EXE.** Запустите новый установщик. Прежняя папка сохраняется рядом как резервная копия. Перенесите нужные данные вручную. Для удаления используйте раздел «Приложения» в параметрах Windows или `Uninstall.exe` в папке программы.
- **ZIP.** Распакуйте новую версию в отдельную папку. Для удаления сохраните нужные файлы отдельно и удалите папку распаковки.
- **EXE.** Run the new installer. The previous directory is kept alongside the new one as a backup. Transfer any needed data manually. Remove the app in Windows Settings → Apps or run `Uninstall.exe` in the application folder.
- **ZIP.** Extract each version separately. To uninstall, save your files elsewhere and remove the extracted folder.
