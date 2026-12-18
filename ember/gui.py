"""Desktop GUI (Tkinter): the nebula face plus live vitals and a life log.

Every launch births a new individual (unless ``--dna`` points to a saved one),
so every launch shows a different face.
"""
from __future__ import annotations

import threading
import time

from .config import Config
from .dna import DNA
from .life import Life
from .nebula import render_face


def run_gui(cfg: Config, dna_path: str | None = None) -> None:
    import tkinter as tk
    from tkinter import ttk

    from PIL import ImageTk

    dna = DNA.load(dna_path) if dna_path else None
    life = Life(cfg, dna)

    root = tk.Tk()
    root.title(f"Ember · {life.dna.fingerprint}")
    root.configure(bg="#07070c")

    face_label = tk.Label(root, bg="#07070c")
    face_label.grid(row=0, column=0, rowspan=2, padx=12, pady=12)

    side = tk.Frame(root, bg="#07070c")
    side.grid(row=0, column=1, sticky="nw", padx=12, pady=12)
    vitals_var = tk.StringVar()
    tk.Label(side, textvariable=vitals_var, justify="left", fg="#e8e8f0", bg="#07070c",
             font=("Courier", 11)).pack(anchor="w")
    temper = "\n".join(f"{k:<12}{v:.2f}" for k, v in life.dna.temperament.items())
    tk.Label(side, text="temperament\n" + temper, justify="left", fg="#9aa0b4", bg="#07070c",
             font=("Courier", 10)).pack(anchor="w", pady=(12, 0))

    log_box = tk.Text(root, width=70, height=12, bg="#0f0f18", fg="#c8c8d8", bd=0)
    log_box.grid(row=1, column=1, sticky="nsew", padx=12, pady=12)
    bar = ttk.Progressbar(side, maximum=1.0, length=200)
    bar.pack(anchor="w", pady=(12, 0))

    state = {"photo": None, "face_age": -1.0}

    def redraw_face() -> None:
        age = life.age_years
        if abs(age - state["face_age"]) >= 0.25:  # re-render as vision matures
            state["face_age"] = age
            state["photo"] = ImageTk.PhotoImage(render_face(life.dna, 384, age))
            face_label.configure(image=state["photo"])

    def on_event(ev: dict) -> None:
        root.after(0, lambda: (log_box.insert("end", f"{ev}\n"), log_box.see("end")))

    life.listeners.append(on_event)

    def loop() -> None:
        while True:
            life.beat()
            time.sleep(life.body.beat_interval)

    def refresh() -> None:
        s = life.snapshot()
        vitals_var.set(
            f"id        {s['fingerprint']}\n"
            f"gen       {s['generation']}\n"
            f"age       {s['age_years']:.2f} y\n"
            f"stage     {s['stage']}\n"
            f"heart     {s['bpm']} bpm\n"
            f"fatigue   {s['fatigue']:.2f}\n"
            f"stress    {s['stress']:.2f}\n"
            f"state     {'asleep' if s['asleep'] else 'awake'}\n"
            f"memories  {s['memories']}")
        bar["value"] = s["fatigue"]
        redraw_face()
        root.after(500, refresh)

    threading.Thread(target=loop, daemon=True).start()
    refresh()
    root.mainloop()
