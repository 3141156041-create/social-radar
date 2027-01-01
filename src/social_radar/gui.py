# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-dd5ea238-3e58e3d0
"""Tk fallback window (--tk): search + save a Markdown report."""
import tkinter as tk
from tkinter import filedialog, messagebox

from . import engine, report as report_mod


def main(argv=None):
    root = tk.Tk()
    root.title("Social Radar — 全球社交雷达")
    root.geometry("620x420")
    tk.Label(root, text="用户名 / 关键词 / 品牌",
             font=("", 16, "bold")).pack(pady=14)
    entry = tk.Entry(root, font=("", 13))
    entry.pack(fill="x", padx=20)
    mode = tk.StringVar(value="username")
    row = tk.Frame(root)
    row.pack(pady=8)
    for value, label in (("username", "用户名"), ("keyword", "关键词"),
                         ("brand", "品牌")):
        tk.Radiobutton(row, text=label, value=value,
                       variable=mode).pack(side="left", padx=6)
    out = tk.Text(root, height=12, wrap="word")
    out.pack(fill="both", expand=True, padx=20, pady=8)
    state = {}

    def run():
        query = entry.get().strip()
        if not query:
            return
        out.delete("1.0", "end")
        out.insert("end", "搜索中…\n")
        root.update_idletasks()
        try:
            rep = engine.build_report(query, mode=mode.get())
        except Exception as exc:
            messagebox.showerror("Social Radar", str(exc))
            return
        state["report"] = rep
        s = rep["summary"]
        out.delete("1.0", "end")
        out.insert("end", "检查 %d · 找到 %d · 不确定 %d · "
                   "未找到 %d · 提及 %d\n\n"
                   % (s["checked"], s["found"], s["unknown"],
                      s["not_found"], s["mentions"]))
        for r in rep["results"]:
            if r["status"] == "found":
                out.insert("end", "%s  %s\n" % (r["name"], r["url"]))

    def save():
        if "report" not in state:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".md",
            initialfile="social-radar-report.md",
            filetypes=[("Markdown", "*.md"), ("HTML", "*.html")])
        if path:
            fmt = "html" if path.endswith(".html") else "md"
            text, _ext = report_mod.export(state["report"], fmt)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            messagebox.showinfo("Social Radar", "已保存：" + path)

    tk.Button(root, text="开始搜索", command=run).pack(pady=4)
    tk.Button(root, text="保存报告", command=save).pack(pady=4)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
