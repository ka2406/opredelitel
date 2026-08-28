"""Окно с правилами / Rules window."""

from __future__ import annotations

import tkinter as tk

from .widgets import FlatButton


class RulesWindow(tk.Toplevel):
    def __init__(self, app) -> None:
        c, f, t = app.colors, app.fonts, app.t
        super().__init__(app, bg=c["bg"])
        self.title(t("rules.title"))
        self.geometry("860x660")
        self.minsize(660, 420)
        self.transient(app)

        header = tk.Frame(self, bg=c["bg"])
        header.pack(fill="x", padx=24, pady=(20, 8))
        tk.Label(
            header, text=t("rules.title"), bg=c["bg"], fg=c["text"], font=f["ui_bold"]
        ).pack(side="left")
        FlatButton(header, c, f, t("rules.close"), self.destroy).pack(side="right")

        body = tk.Frame(self, bg=c["panel"], highlightbackground=c["line"], highlightthickness=1)
        body.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        scrollbar = tk.Scrollbar(body, bg=c["panel"], troughcolor=c["panel_alt"], bd=0)
        scrollbar.pack(side="right", fill="y")
        text = tk.Text(
            body,
            bg=c["panel"],
            fg=c["text"],
            font=f["mono"],
            wrap="word",
            padx=20,
            pady=16,
            bd=0,
            highlightthickness=0,
            spacing1=2,
            spacing3=2,
            yscrollcommand=scrollbar.set,
        )
        text.pack(side="left", fill="both", expand=True)
        text.insert("1.0", t("rules.body"))
        text.configure(state="disabled")
        scrollbar.configure(command=text.yview)

        self.bind("<Escape>", lambda _e: self.destroy())
