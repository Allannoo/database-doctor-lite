# Database Doctor Lite

Локальная диагностика схем PostgreSQL. Бесплатная версия проверяет текстовые файлы SQL/DDL и создаёт отчёт. SQL не исполняется и не отправляется на сервер.

## Скачать для Windows

**[Скачать для Windows x64 (ZIP)](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-rc.8-free-preview/Database-Doctor-Lite-1.0.0-rc.8-free-preview-windows-x64.zip)** · [SHA-256](https://github.com/Allannoo/database-doctor-lite/releases/download/v1.0.0-rc.8-free-preview/Database-Doctor-Lite-1.0.0-rc.8-free-preview-windows-x64.zip.sha256) · [Страница релиза](https://github.com/Allannoo/database-doctor-lite/releases/tag/v1.0.0-rc.8-free-preview)

1. Распакуй весь ZIP в локальную папку Windows.
2. Запусти `DatabaseDoctor.exe`. Устанавливать Python отдельно не нужно.
3. Нажми «Открыть демо-отчёт» или выбери свой файл SQL/DDL.

Это неподписанная предварительная Free-сборка. Она не включает оплату, активацию или модули Pro. Если Windows блокирует запуск, не отключай защиту.

## Запуск исходников / Run from source

`Code → Download ZIP` скачивает исходный код, а не приложение Windows. Для консольной версии нужен Python 3.10+ без сторонних пакетов.

```powershell
python -B src/doctor.py examples/demo.sql --lang en --format html --output doctor-report.html
python -B -m unittest discover -s tests -v
```

[Совместимость](docs/COMPATIBILITY.md) · [Поддержка](SUPPORT.md)
