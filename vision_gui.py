"""Taktical Vision – Genesis I: native, schreibgeschützte Datenbankansicht."""
import argparse
import json
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path

FIELDS = ('id', 'time', 'information_id', 'source', 'codec', 'category', 'status')
PAGE_SIZE = 100


FILTERS = ("information_id", "source", "codec", "category", "status")

def where_clause(filters=None):
    filters = filters or {}
    if set(filters) - set(FILTERS):
        raise ValueError("Unbekannter Filter")
    pairs = [(k, v) for k, v in filters.items() if v is not None and v != ""]
    return (" WHERE " + " AND ".join(k + " = ?" for k, v in pairs) if pairs else "", [v for k, v in pairs])

def consensus_text(database, filters=None):
    where, values = where_clause(filters)
    uri = Path(database).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True, timeout=5)) as db:
        rows = db.execute("SELECT codec, category, status, COUNT(*) FROM results" + where + " GROUP BY codec, category, status", values)
        counts = [Counter() for _ in range(3)]
        total = 0
        for codec, category, status, n in rows:
            total += n
            for counter, value in zip(counts, (codec, category, status)):
                counter[value or "(ohne Angabe)"] += n
    lines = [f"Die Auswahl umfasst {total} gespeicherte Datensätze."]
    for label, counter in zip(("Codecs", "Kategorien", "Status"), counts):
        if counter:
            lines.append(label + ": " + ", ".join(f"{k} ({v})" for k, v in counter.most_common()) + ".")
    lines.extend(["Häufigkeiten sind kein Wahrheitsnachweis. Funktionsdetails und Systemmeldungen können mitgezählt sein.", "Keine semantische Konsensbildung oder Widerspruchsprüfung.", "Muss ich erst bauen. Kontextanalyse. Stay tuned."])
    return "\n".join(lines)

def read_page(database, offset=0, filters=None):
    if type(offset) is not int or offset < 0:
        raise ValueError('Ungültiger Offset')
    uri = Path(database).resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True, timeout=5)) as db:
        db.row_factory = sqlite3.Row
        where, values = where_clause(filters)
        rows = db.execute('SELECT ' + ', '.join(FIELDS) +
                          ' FROM results' + where + ' ORDER BY rowid ASC LIMIT ? OFFSET ?',
                          values + [PAGE_SIZE + 1, offset]).fetchall()
        return [dict(row) for row in rows[:PAGE_SIZE]], len(rows) > PAGE_SIZE


def read_record(database, identifier):
    uri = Path(database).resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True, timeout=5)) as db:
        db.row_factory = sqlite3.Row
        row = db.execute('SELECT * FROM results WHERE id = ?', (identifier,)).fetchone()
        if row is None:
            raise ValueError('Datensatz nicht gefunden')
        result = dict(row)
        result['payload'] = json.loads(result['payload'])
        return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', default='data/vision_eda.db')
    args = parser.parse_args(argv)
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    root = tk.Tk()
    root.title('Taktical Vision – Genesis I | Vision-EDA')
    root.geometry('1250x720')
    database = tk.StringVar(value=args.database)
    status = tk.StringVar()
    offset = 0
    more = False
    bar = ttk.Frame(root, padding=8)
    bar.pack(fill='x')
    ttk.Label(bar, textvariable=database).pack(side='left', fill='x', expand=True)
    panes = ttk.Panedwindow(root, orient='horizontal')
    panes.pack(fill='both', expand=True)
    left = ttk.Labelframe(panes, text='Vision-EDA – Datenbank', padding=8)
    right = ttk.Labelframe(panes, text='Vision-IFC – Aktuelles Ergebnis', padding=8)
    panes.add(left, weight=1)
    panes.add(right, weight=1)
    filter_box = ttk.Labelframe(left, text='Filter', padding=4)
    filter_box.pack(fill='x')
    filter_vars = {}
    active_filters = {}
    for i, (field, label) in enumerate(zip(FILTERS, ('Informations-ID', 'Quelle', 'Codec', 'Kategorie', 'Status'))):
        ttk.Label(filter_box, text=label).grid(row=i, column=0, sticky='w')
        var = tk.StringVar()
        filter_vars[field] = var
        ttk.Entry(filter_box, textvariable=var).grid(row=i, column=1, sticky='ew')
    filter_box.columnconfigure(1, weight=1)
    consensus = tk.BooleanVar(value=False)
    ttk.Checkbutton(filter_box, text='Konsens-Textausgabe', variable=consensus).grid(row=5, column=0, columnspan=2, sticky='w')
    table = ttk.Frame(left, padding=8)
    table.pack(fill='both', expand=True)
    tree = ttk.Treeview(table, columns=FIELDS, show='headings', selectmode='browse')
    for field in FIELDS:
        tree.heading(field, text=field)
        tree.column(field, width=160, stretch=False)
    sy = ttk.Scrollbar(table, orient='vertical', command=tree.yview)
    sx = ttk.Scrollbar(table, orient='horizontal', command=tree.xview)
    tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
    tree.grid(row=0, column=0, sticky='nsew')
    sy.grid(row=0, column=1, sticky='ns')
    sx.grid(row=1, column=0, sticky='ew')
    table.rowconfigure(0, weight=1)
    table.columnconfigure(0, weight=1)
    detail = tk.Text(left, height=12, wrap='word', state='disabled')
    detail.pack(fill='both', padx=8, pady=8)
    nav = ttk.Frame(left, padding=8)
    nav.pack(fill='x')
    ttk.Label(nav, textvariable=status).pack(side='left')

    def show(value=''):
        detail.configure(state='normal')
        detail.delete('1.0', 'end')
        detail.insert('1.0', value)
        detail.configure(state='disabled')

    def refresh():
        nonlocal more
        tree.delete(*tree.get_children())
        show()
        more = False
        try:
            rows, more = read_page(database.get(), offset, active_filters)
            for row in rows:
                tree.insert('', 'end', iid=row['id'], values=[row[f] for f in FIELDS])
            status.set(f'Datensätze {offset + 1}–{offset + len(rows)}' if rows else 'Keine Datensätze')
        except (sqlite3.Error, OSError, ValueError) as exc:
            status.set('Datenbank nicht lesbar')
            show(str(exc))
        prev.configure(state='normal' if offset else 'disabled')
        nxt.configure(state='normal' if more else 'disabled')

    def apply_filters():
        nonlocal offset, active_filters
        active_filters = {k: v.get() for k, v in filter_vars.items() if v.get() != ''}
        offset = 0
        refresh()
        if consensus.get():
            try:
                rendered = consensus_text(database.get(), active_filters)
            except (sqlite3.Error, OSError, ValueError) as exc:
                rendered = str(exc)
            summary_view.configure(state='normal')
            summary_view.delete('1.0', 'end')
            summary_view.insert('1.0', rendered)
            summary_view.configure(state='disabled')
        else:
            summary_view.configure(state='normal')
            summary_view.delete('1.0', 'end')
            summary_view.configure(state='disabled')

    def reset_filters():
        for var in filter_vars.values():
            var.set('')
        apply_filters()

    def move(delta):
        nonlocal offset
        offset = max(0, offset + delta)
        refresh()

    def choose():
        nonlocal offset
        path = filedialog.askopenfilename(filetypes=[('SQLite', '*.db *.sqlite *.sqlite3'), ('Alle Dateien', '*')])
        if path:
            database.set(path)
            offset = 0
            apply_filters()

    def selected(event=None):
        ids = tree.selection()
        if ids:
            try:
                show(json.dumps(read_record(database.get(), ids[0]), ensure_ascii=False, indent=2))
            except (sqlite3.Error, OSError, ValueError) as exc:
                messagebox.showerror('Vision-EDA', str(exc))

    ttk.Label(right, text='Information (Text oder JSON)').pack(anchor='w')
    entry = tk.Text(right, height=5, wrap='word')
    entry.pack(fill='x')
    codec = tk.StringVar(value='Vision-IFC')
    ttk.Combobox(right, textvariable=codec, values=('Vision-IFC', 'Vision-BLC'), state='readonly').pack(fill='x')
    as_json = tk.BooleanVar(value=False)
    store = tk.BooleanVar(value=False)
    ttk.Checkbutton(right, text='JSON-Eingabe', variable=as_json).pack(anchor='w')
    ttk.Checkbutton(right, text='Funktionsdetails separat speichern', variable=store).pack(anchor='w')
    ttk.Label(right, text='Gesamtergebnisse werden gespeichert.').pack(anchor='w')
    result_view = tk.Text(right, wrap='word', state='disabled')

    def execute():
        try:
            from core.vision_system import VisionSystem
            raw = entry.get('1.0', 'end-1c')
            value = json.loads(raw) if as_json.get() else raw
            with VisionSystem(database.get()) as vision:
                result = vision.process(value, [codec.get()], source='gui', store_details=store.get())
            rendered = json.dumps(result, ensure_ascii=False, indent=2)
        except Exception as exc:
            rendered = f'Fehler: {exc}'
        result_view.configure(state='normal')
        result_view.delete('1.0', 'end')
        result_view.insert('1.0', rendered)
        result_view.configure(state='disabled')
        apply_filters()

    ttk.Button(right, text='Verarbeiten', command=execute).pack(anchor='w', pady=6)
    result_view.pack(fill='both', expand=True)
    ttk.Label(right, text='Konsens-Textausgabe (vorläufig)').pack(anchor='w')
    summary_view = tk.Text(right, height=8, wrap='word', state='disabled')
    summary_view.pack(fill='both', expand=True)
    ttk.Button(filter_box, text='Anwenden', command=apply_filters).grid(row=6, column=0)
    ttk.Button(filter_box, text='Zurücksetzen', command=reset_filters).grid(row=6, column=1)
    tree.bind('<<TreeviewSelect>>', selected)
    ttk.Button(bar, text='Datenbank öffnen', command=choose).pack(side='right')
    ttk.Button(bar, text='Aktualisieren', command=apply_filters).pack(side='right')
    nxt = ttk.Button(nav, text='Weiter', command=lambda: move(PAGE_SIZE))
    nxt.pack(side='right')
    prev = ttk.Button(nav, text='Zurück', command=lambda: move(-PAGE_SIZE))
    prev.pack(side='right')
    refresh()
    root.mainloop()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
