# Windows x64 · Free 1.0.0-rc.9

Для ZIP нужны .NET Framework 4.x и Microsoft Visual C++ v14 x64. Если Windows сообщает об отсутствии VCRUNTIME, установите [официальный пакет Microsoft](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist). PostgreSQL и отдельный Python для запуска ZIP не нужны.

1. Загрузите ZIP и одноимённый файл `.sha256` из [выпуска Free](https://github.com/Allannoo/database-doctor-lite/releases/tag/v1.0.0-rc.9-free-preview).
2. В PowerShell выполните команду ниже. Сравните результат с первым полем файла контрольной суммы. Совпадение проверяет целостность, личность издателя оно не удостоверяет. Исполняемый файл предварительной версии не подписан. Не обходите предупреждения защиты.
3. Распакуйте ZIP полностью и запустите `DatabaseDoctor.exe`. Отчёт открывается в браузере из временной папки. При необходимости сохраните его копию. После работы удалите ненужные отчёты с именами объектов схемы.
4. Для обновления используйте новую папку и повторите проверку. Для удаления отключите запись MCP в клиенте и удалите папку программы. Свои исходники и отчёты храните отдельно.

```powershell
Get-FileHash -Algorithm SHA256 .\Database-Doctor-Lite-1.0.0-rc.9-free-preview-windows-x64.zip
```

The Windows ZIP requires .NET Framework 4.x and Visual C++ v14 x64. Compare the digest against the release checksum, then extract the entire ZIP into a new directory. This is an unsigned preview. Do not bypass security prompts. Run `DatabaseDoctor.exe`. HTML reports are local temporary files. Save necessary reports separately and remove sensitive reports after use. To upgrade, use a fresh directory. To uninstall, remove the MCP configuration from your client and delete the application folder.
