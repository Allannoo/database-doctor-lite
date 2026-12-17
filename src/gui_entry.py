"""Free Windows desktop entry point. SQL is read, never executed."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

TITLE = "Database Doctor Lite | Free"
APP = Path(__file__).resolve().parent
PRO_INFO = 'https://github.com/Allannoo/database-doctor-lite/blob/main/docs/PRO.md'


def pro_options(parent, english):
    text = ('Вы уже получили пакет Pro? Распакуйте его отдельно, откройте Doctor и нажмите '
            '«Активировать Pro из файла».\n\nОткрыть описание Pro и статус продаж на GitHub?',
            'Already have a Pro package? Extract it separately, open Doctor and select '
            '“Activate Pro from file”.\n\nOpen Pro features and sales availability on GitHub?')[english]
    if messagebox.askyesno('Database Doctor Lite | Pro',text,parent=parent):
        try:
            os.startfile(PRO_INFO)
        except OSError:
            messagebox.showinfo('Database Doctor Lite | Pro',PRO_INFO,parent=parent)


def report(source, lang):
    path = Path(tempfile.mkdtemp(prefix="doctor-free-")) / "report.html"
    runtime = Path(sys.executable).with_name("python.exe")
    cmd = [str(runtime), "-B", "-E", "-s", str(APP / "doctor.py"), str(source),
           "--lang", lang, "--format", "html", "--output", str(path)]
    result = subprocess.run(cmd, capture_output=True, timeout=60, creationflags=subprocess.CREATE_NO_WINDOW)
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(result.stderr.decode("utf-8", errors="replace").strip()
                         or "Could not generate the report.")
    return path


def main():
    demo = APP / "examples" / "demo.sql"
    root = tk.Tk()
    if sys.argv[1:] == ["--self-test"]:
        root.withdraw()
        root.update()
        for lang in ("ru", "en"):
            p = report(demo, lang)
            with p.open(encoding="utf-8") as f:
                html = f.read().lower()
            assert "<html" in html and "pk001" in html
            p.unlink()
            p.parent.rmdir()
        root.destroy()
        return
    root.title(TITLE)
    root.minsize(440, 240)
    pane = ttk.Frame(root, padding=24)
    pane.pack(fill="both", expand=True)
    lang = tk.StringVar(value="ru")
    heading = ttk.Label(pane, text=TITLE, font=("Segoe UI", 15))
    heading.pack(anchor="w", pady=(0, 10))
    subtitle = ttk.Label(pane)
    subtitle.pack(anchor="w", pady=(0, 12))
    selector = ttk.Combobox(pane, textvariable=lang, values=("ru", "en"), state="readonly", width=5)
    selector.pack(anchor="w")
    status = ttk.Label(pane, wraplength=390)
    status.pack(side="bottom", anchor="w", pady=(10, 0))

    def words(ru, en):
        return ru if lang.get() == "ru" else en

    def process(pick_demo=False):
        source = str(demo) if pick_demo else filedialog.askopenfilename(
            parent=root, filetypes=[("PostgreSQL SQL / DDL", "*.sql *.ddl")])
        if not source:
            return
        try:
            path = report(source, lang.get())
            status.config(text=words("Отчёт сохранён: ", "Report saved: ") + str(path))
            os.startfile(path)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            messagebox.showerror(TITLE, str(error), parent=root)

    browse = ttk.Button(pane, command=process)
    browse.pack(anchor="w", pady=(8, 4))
    example = ttk.Button(pane, command=lambda: process(True))
    example.pack(anchor="w")
    pro = ttk.Button(pane, command=lambda: pro_options(root, lang.get() == 'en'))
    pro.pack(anchor="w", pady=(8,0))

    def labels(_=None):
        subtitle.config(text=words("Локальная проверка схемы PostgreSQL", "Offline PostgreSQL schema check"))
        browse.config(text=words("Открыть файл SQL…", "Open SQL file…"))
        example.config(text=words("Открыть демо-отчёт", "Open demo report"))
        pro.config(text=words("Версия Pro и активация…","Pro edition and activation…"))

    selector.bind("<<ComboboxSelected>>", labels)
    labels()
    root.mainloop()


if __name__ == "__main__":
    main()
