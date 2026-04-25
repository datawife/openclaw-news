"""Tkinter GUI scaffold for the local news tool."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .config import APP_NAME, DEFAULT_EXPORT_DIR
from .pipeline import run_manual_collection
from .storage import Storage


class OpenClawNewsApp(ttk.Frame):
    def __init__(self, master: tk.Tk, storage: Storage) -> None:
        super().__init__(master)
        self.master = master
        self.storage = storage
        self.master.title(APP_NAME)
        self.master.geometry("1000x700")
        self.pack(fill=tk.BOTH, expand=True)
        self._build()

    def _build(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        self.sources_tab = ttk.Frame(notebook)
        self.languages_tab = ttk.Frame(notebook)
        self.keywords_tab = ttk.Frame(notebook)
        self.templates_tab = ttk.Frame(notebook)
        self.run_tab = ttk.Frame(notebook)

        notebook.add(self.sources_tab, text="Sources")
        notebook.add(self.languages_tab, text="Languages")
        notebook.add(self.keywords_tab, text="Keywords")
        notebook.add(self.templates_tab, text="Templates")
        notebook.add(self.run_tab, text="Run")

        self._build_sources_tab()
        self._build_languages_tab()
        self._build_keywords_tab()
        self._build_templates_tab()
        self._build_run_tab()

    def _build_sources_tab(self) -> None:
        self.sources_list = tk.Listbox(self.sources_tab)
        self.sources_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(12, 6), pady=12)

        controls = ttk.Frame(self.sources_tab)
        controls.pack(side=tk.RIGHT, fill=tk.Y, padx=(6, 12), pady=12)

        ttk.Label(controls, text="Name").pack(anchor=tk.W)
        self.source_name_entry = ttk.Entry(controls, width=40)
        self.source_name_entry.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(controls, text="Homepage URL").pack(anchor=tk.W)
        self.source_url_entry = ttk.Entry(controls, width=40)
        self.source_url_entry.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(controls, text="Language code").pack(anchor=tk.W)
        self.source_language_entry = ttk.Entry(controls, width=40)
        self.source_language_entry.pack(fill=tk.X, pady=(0, 8))

        ttk.Button(controls, text="Add source", command=self._add_source).pack(fill=tk.X, pady=(4, 4))
        ttk.Button(controls, text="Remove selected", command=self._delete_source).pack(fill=tk.X)

        self._refresh_sources()

    def _build_languages_tab(self) -> None:
        self.languages_list = tk.Listbox(self.languages_tab)
        self.languages_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(12, 6), pady=12)

        controls = ttk.Frame(self.languages_tab)
        controls.pack(side=tk.RIGHT, fill=tk.Y, padx=(6, 12), pady=12)

        ttk.Label(controls, text="Code").pack(anchor=tk.W)
        self.language_code_entry = ttk.Entry(controls, width=40)
        self.language_code_entry.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(controls, text="Name").pack(anchor=tk.W)
        self.language_name_entry = ttk.Entry(controls, width=40)
        self.language_name_entry.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(controls, text="Script").pack(anchor=tk.W)
        self.language_script_entry = ttk.Entry(controls, width=40)
        self.language_script_entry.pack(fill=tk.X, pady=(0, 8))

        ttk.Button(controls, text="Add language", command=self._add_language).pack(fill=tk.X, pady=(4, 4))
        ttk.Button(controls, text="Remove selected", command=self._delete_language).pack(fill=tk.X)

        self._refresh_languages()

    def _build_keywords_tab(self) -> None:
        self.keywords_list = tk.Listbox(self.keywords_tab)
        self.keywords_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(12, 6), pady=12)

        controls = ttk.Frame(self.keywords_tab)
        controls.pack(side=tk.RIGHT, fill=tk.Y, padx=(6, 12), pady=12)

        ttk.Label(controls, text="Keyword or phrase").pack(anchor=tk.W)
        self.keyword_entry = ttk.Entry(controls, width=40)
        self.keyword_entry.pack(fill=tk.X, pady=(0, 8))

        ttk.Button(controls, text="Add keyword", command=self._add_keyword).pack(fill=tk.X, pady=(4, 4))
        ttk.Button(controls, text="Remove selected", command=self._delete_keyword).pack(fill=tk.X)

        self._refresh_keywords()

    def _build_templates_tab(self) -> None:
        wrapper = ttk.Frame(self.templates_tab)
        wrapper.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        top = ttk.Frame(wrapper)
        top.pack(fill=tk.X)
        ttk.Label(top, text="Template name").pack(side=tk.LEFT)
        self.template_name_entry = ttk.Entry(top, width=30)
        self.template_name_entry.pack(side=tk.LEFT, padx=(8, 8))
        ttk.Button(top, text="Save template", command=self._save_template).pack(side=tk.LEFT)

        self.template_text = tk.Text(wrapper, wrap=tk.WORD)
        self.template_text.pack(fill=tk.BOTH, expand=True, pady=(12, 0))

        default_template = self.storage.default_template()
        self.template_name_entry.insert(0, default_template.name)
        self.template_text.insert("1.0", default_template.body)

    def _build_run_tab(self) -> None:
        wrapper = ttk.Frame(self.run_tab)
        wrapper.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        ttk.Label(
            wrapper,
            text=(
                "Run the local collection pipeline manually and export the latest "
                "matching results as Markdown."
            ),
            justify=tk.LEFT,
        ).pack(anchor=tk.W, pady=(0, 12))

        buttons = ttk.Frame(wrapper)
        buttons.pack(anchor=tk.W, pady=(0, 12))

        ttk.Label(buttons, text="Window hours").pack(side=tk.LEFT)
        self.window_hours_var = tk.StringVar(value="24")
        ttk.Combobox(
            buttons,
            textvariable=self.window_hours_var,
            values=("24", "48", "72"),
            width=8,
            state="readonly",
        ).pack(side=tk.LEFT, padx=(8, 12))

        ttk.Button(
            buttons,
            text="Run collection and export Markdown",
            command=self._run_collection,
        ).pack(side=tk.LEFT)

        self.run_status = tk.StringVar(value="Ready.")
        ttk.Label(wrapper, textvariable=self.run_status).pack(anchor=tk.W)

    def _refresh_sources(self) -> None:
        self.sources_list.delete(0, tk.END)
        for source in self.storage.list_sources():
            self.sources_list.insert(
                tk.END,
                f"{source.id}: {source.name} [{source.language_code}] {source.homepage_url}",
            )

    def _refresh_languages(self) -> None:
        self.languages_list.delete(0, tk.END)
        for language in self.storage.list_languages():
            suffix = f" ({language.script})" if language.script else ""
            self.languages_list.insert(
                tk.END, f"{language.code}: {language.name}{suffix}"
            )

    def _refresh_keywords(self) -> None:
        self.keywords_list.delete(0, tk.END)
        for keyword in self.storage.list_keywords():
            self.keywords_list.insert(tk.END, keyword)

    def _add_source(self) -> None:
        name = self.source_name_entry.get().strip()
        url = self.source_url_entry.get().strip()
        language = self.source_language_entry.get().strip()
        if not (name and url and language):
            messagebox.showerror("Missing data", "Name, URL, and language code are required.")
            return
        self.storage.add_source(name=name, homepage_url=url, language_code=language)
        self.source_name_entry.delete(0, tk.END)
        self.source_url_entry.delete(0, tk.END)
        self.source_language_entry.delete(0, tk.END)
        self._refresh_sources()

    def _delete_source(self) -> None:
        selection = self.sources_list.curselection()
        if not selection:
            return
        item = self.sources_list.get(selection[0])
        source_id = int(item.split(":", 1)[0])
        self.storage.delete_source(source_id)
        self._refresh_sources()

    def _add_language(self) -> None:
        code = self.language_code_entry.get().strip()
        name = self.language_name_entry.get().strip()
        script = self.language_script_entry.get().strip()
        if not (code and name):
            messagebox.showerror("Missing data", "Code and name are required.")
            return
        self.storage.add_language(code=code, name=name, script=script)
        self.language_code_entry.delete(0, tk.END)
        self.language_name_entry.delete(0, tk.END)
        self.language_script_entry.delete(0, tk.END)
        self._refresh_languages()

    def _delete_language(self) -> None:
        selection = self.languages_list.curselection()
        if not selection:
            return
        item = self.languages_list.get(selection[0])
        code = item.split(":", 1)[0]
        self.storage.delete_language(code)
        self._refresh_languages()

    def _add_keyword(self) -> None:
        keyword = self.keyword_entry.get().strip()
        if not keyword:
            messagebox.showerror("Missing data", "Keyword is required.")
            return
        self.storage.add_keyword(keyword)
        self.keyword_entry.delete(0, tk.END)
        self._refresh_keywords()

    def _delete_keyword(self) -> None:
        selection = self.keywords_list.curselection()
        if not selection:
            return
        keyword = self.keywords_list.get(selection[0])
        self.storage.delete_keyword(keyword)
        self._refresh_keywords()

    def _save_template(self) -> None:
        name = self.template_name_entry.get().strip()
        body = self.template_text.get("1.0", tk.END).strip()
        if not (name and body):
            messagebox.showerror("Missing data", "Template name and body are required.")
            return
        self.storage.save_template(name=name, body=body, is_default=True)
        self.run_status.set(f"Saved template: {name}")

    def _run_collection(self) -> None:
        export_dir = DEFAULT_EXPORT_DIR
        export_dir.mkdir(parents=True, exist_ok=True)
        destination = filedialog.asksaveasfilename(
            title="Save Markdown report",
            defaultextension=".md",
            initialdir=str(export_dir),
            initialfile="openclaw_news_report.md",
            filetypes=[("Markdown files", "*.md"), ("All files", "*.*")],
        )
        if not destination:
            return

        window_hours = int(self.window_hours_var.get())
        report = run_manual_collection(
            storage=self.storage,
            window_hours=window_hours,
            output_path=Path(destination),
        )
        self.run_status.set(
            "Collected "
            f"{report.total_articles} articles, matched {report.matched_articles}, "
            f"errors {len(report.errors)}."
        )
        if report.errors:
            messagebox.showwarning(
                "Collection completed with errors",
                "\n".join(report.errors[:10]),
            )


def launch_gui(storage: Storage) -> None:
    root = tk.Tk()
    OpenClawNewsApp(root, storage)
    root.mainloop()
