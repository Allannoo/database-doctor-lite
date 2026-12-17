# Database Doctor Lite Free · MCP

## Настройка

1. Распакуйте приложение. В примере папка с каталогами `runtime` и `app` называется `C:/Doctor`. Подставьте свои абсолютные пути во все поля.
2. Создайте отдельную локальную папку `C:/DoctorInputs` с разрешёнными для анализа файлами. Для проверки создайте `sample.sql` с текстом `CREATE TABLE sample(id integer);`. Доступ к домашнему каталогу и проекту целиком не требуется.
3. Подключите один из вариантов ниже и перезапустите клиент. При запуске из исходников замените `command` на абсолютный путь к Python и путь к скрипту на путь к `src/doctor.py`.
4. Попросите агента «Вызови doctor_analyze для sample.sql на русском. Объясни PK001 через doctor_explain. Ничего не изменяй». Ожидается одна таблица, код `PK001` и объяснение отсутствующего первичного ключа.

## Setup

1. Extract the application. Replace `C:/Doctor` with the absolute path containing `runtime` and `app`. Source users can point `command` to Python and the script argument to the absolute path of `src/doctor.py`.
2. Create a dedicated local directory `C:/DoctorInputs`. Put only approved files there. Save `CREATE TABLE sample(id integer);` in `sample.sql`.
3. Choose one configuration below. Restart the client and ask it to run `doctor_analyze` on `sample.sql`, then `doctor_explain` on `PK001`. Expect one table and an explanation of the missing primary key.

### [Codex](https://developers.openai.com/codex/mcp/) · config.toml

```toml
[mcp_servers.database_doctor]
command = "C:/Doctor/runtime/python.exe"
args = ["-B", "-E", "-s", "C:/Doctor/app/doctor.py", "--mcp", "--root", "C:/DoctorInputs"]
tool_timeout_sec = 12
```

### Claude Desktop · Cursor · stdio

```json
{
  "mcpServers": {
    "database_doctor": {
      "command": "C:/Doctor/runtime/python.exe",
      "args": ["-B", "-E", "-s", "C:/Doctor/app/doctor.py", "--mcp", "--root", "C:/DoctorInputs"]
    }
  }
}
```

### [Claude Code](https://code.claude.com/docs/en/mcp)

```powershell
claude mcp add --transport stdio database_doctor -- "C:/Doctor/runtime/python.exe" -B -E -s "C:/Doctor/app/doctor.py" --mcp --root "C:/DoctorInputs"
```

## Вызовы и ответы · Calls and results

| Инструмент / Tool | Аргументы / Arguments |
|---|---|
| `doctor_analyze` | `{"path":"sample.sql","kind":"sql","lang":"ru"}` |
| `doctor_explain` | `{"rule":"PK001","lang":"en"}` |

По умолчанию используются `kind=sql` и `lang=en`. `status=incomplete` означает пропущенные проверки. Изучите `reasons`, даже если замечаний нет. Список замечаний ограничен 40 записями, `omitted` показывает число остальных. `input_not_available_or_not_supported` означает, что следует проверить путь, формат UTF-8, разрешения и размер. Лимит составляет 8 МиБ на файл. Используйте обычные файлы в папке `--root`, без символьных ссылок, скрытых каталогов и `..`.

Defaults are `kind=sql` and `lang=en`. Check `reasons` when `status=incomplete`, even with zero findings. At most 40 findings are returned. `omitted` counts the rest. On `input_not_available_or_not_supported`, check the relative path, UTF-8 encoding, permissions and 8 MiB per-file limit. Use regular files under `--root` without links, hidden directories or `..`.

## Границы доступа · Access boundaries

Doctor работает через локальные потоки stdio, без сетевого порта. SQL не исполняется. Нет доступа к профилям подключения и записи в базу. В результатах нет исходного текста, имён файлов и объектов. Клиент может сохранить или передать модели аргументы запроса и результаты. Не помещайте секреты и клиентские данные в разрешённую папку.

Doctor uses local stdio with no listening port, SQL execution, connection profiles or writes. Responses omit input text, filenames and database object names. The client may log or transmit arguments and tool results to the model. Keep secrets and customer data outside the allowed directory.

Примеры настроек не подтверждают тестирование всех версий клиентов. Смотрите результаты проверки конкретной сборки в заметках выпуска. Configuration examples are version-dependent. See release notes for actual client acceptance results.
