# Database Doctor Lite Free

## Уведомления о сторонних компонентах

Для запуска из исходников используется установленный вами Python. Сборка Free
для Windows x64 включает компоненты ниже. Сохранены исходные тексты лицензий,
в том числе уведомления для встроенных в Python библиотек. Поставляется часть
штатных файлов среды Python и Tcl/Tk без правок их исходного кода. Добавлен
файл `runtime/python313._pth` для локального поиска модулей.

В ZIP находятся перечень компонентов `SBOM.cdx.json` и контрольные суммы
`FILE-MANIFEST.json`. Они помогают сверить файлы и не удостоверяют издателя.
Для запуска требуются системные .NET Framework 4.x и Microsoft Visual C++ v14
x64. При необходимости установите [официальный пакет Microsoft](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist).

## Windows x64 components

Source users supply their own Python installation. The Free Windows archive
ships a subset of the following runtimes, retaining the original code and
adding a local module search path in `runtime/python313._pth`. The app license
does not override third-party terms. .NET Framework 4.x and Visual C++ v14
x64 are system prerequisites and are excluded from the archive.

| Component | Origin and license | Notice inside the ZIP |
|---|---|---|
| CPython 3.13.17 | [PSF license and incorporated notices](https://github.com/python/cpython/blob/v3.13.17/Doc/license.rst) | `runtime/LICENSE.txt` and `licenses/CPYTHON-3.13.17.rst` |
| Tcl 8.6.15 | [Tcl terms](https://github.com/tcltk/tcl/blob/core-8-6-15/license.terms) | `runtime/tcl/tcl8.6/license.terms` |
| Tk 8.6.15 | [Tk terms](https://github.com/tcltk/tk/blob/core-8-6-15/license.terms) | `runtime/tcl/tk8.6/license.terms` |
| zlib 1.3.1 | [zlib terms](https://github.com/madler/zlib/blob/v1.3.1/LICENSE) | `licenses/ZLIB-1.3.1.txt` |

The Python license document reproduces notices for the wider distribution.
Use `SBOM.cdx.json` for the actual files shipped here. The package is for
local Doctor checks only. It has no package manager or external Python
packages. Use a maintained Python installation for unrelated programs.
