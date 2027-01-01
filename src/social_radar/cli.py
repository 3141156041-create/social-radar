# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-dd5ea238-3e58e3d0
"""命令行 · CLI.

Examples:
  social-radar search octocat
  social-radar search someone@example.com   (auto: email, masked)
  social-radar search 13800000000           (auto: phone, masked)
  social-radar search "AI tools" --mode keyword --format html -o r.html
  social-radar search mybrand --mode brand --scope china
  social-radar platforms
  social-radar demo --format md
  social-radar update
Public content only: no login, no private data.
"""
import argparse
import sys

from . import __version__, engine, platforms as pf, report as report_mod
from . import updates
from .i18n import LANGS


def _print_summary(rep):
    s = rep["summary"]
    print("%s · %s · checked %d · found %d · unknown %d · "
          "not found %d · mentions %d"
          % (rep["query"], rep["mode"], s["checked"], s["found"],
             s["unknown"], s["not_found"], s["mentions"]))
    for c in rep.get("identifier_checks") or []:
        mark = {"found": "[+]", "unknown": "[?]",
                "not_found": "[-]"}[c["status"]]
        print("%s %-22s %3d%%  %s" % (mark, c["name"],
                                      c["confidence"], c["detail"]))
    for r in rep["results"]:
        mark = {"found": "[+]", "unknown": "[?]",
                "not_found": "[-]"}[r["status"]]
        print("%s %-22s %3d%%  %s" % (mark, r["name"],
                                      r["confidence"], r["url"]))
    for m in rep["mentions"][:20]:
        print("  * [%s] %s %s" % (m["source"], m["title"], m["url"]))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="social-radar",
        description="Global public social search + report "
                    "(public content only).")
    parser.add_argument("--version", action="version",
                        version="social-radar " + __version__)
    parser.add_argument("--lang", choices=LANGS, default="zh-CN",
                        help="interface language")
    sub = parser.add_subparsers(dest="cmd")

    p_search = sub.add_parser("search", help="search and report")
    p_search.add_argument("query")
    p_search.add_argument("--mode", default="auto",
                          choices=["auto", "username", "email",
                                   "phone", "keyword", "brand"])
    p_search.add_argument("--scope", default="all",
                          help="all/global/china/china-only or a category")
    p_search.add_argument("--no-mentions", action="store_true")
    p_search.add_argument("--format", default="",
                          choices=["", "md", "html", "json", "csv"])
    p_search.add_argument("-o", "--output", default="")

    p_demo = sub.add_parser("demo", help="offline sample report")
    p_demo.add_argument("--format", default="",
                        choices=["", "md", "html", "json", "csv"])
    p_demo.add_argument("-o", "--output", default="")

    sub.add_parser("platforms", help="list the platform directory")
    sub.add_parser("update", help="check for a newer release")
    sub.add_parser("gui", help="open the window")

    args = parser.parse_args(argv)
    if args.cmd in (None, "gui"):
        from .webui import main as web_main
        return web_main()
    if args.cmd == "platforms":
        for p in pf.PLATFORMS:
            print("%-16s %-24s %-14s %s"
                  % (p["id"], p["name"], p["category"], p["region"]))
        print("total:", len(pf.PLATFORMS))
        return 0
    if args.cmd == "update":
        info = updates.check_software_update()
        print("current v%s · latest %s · update: %s"
              % (info["current"], info["latest"] or "?",
                 info["update"]))
        if info["error"]:
            print("check failed (offline?):", info["error"])
        return 0
    if args.cmd == "demo":
        rep = engine.demo_report()
    else:
        rep = engine.build_report(
            args.query, mode=args.mode, scope=args.scope,
            with_mentions=not args.no_mentions)
    if args.format or args.output:
        fmt = args.format or "md"
        text, ext = report_mod.export(rep, fmt)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(text)
            print("saved:", args.output)
        else:
            sys.stdout.write(text)
    else:
        _print_summary(rep)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
