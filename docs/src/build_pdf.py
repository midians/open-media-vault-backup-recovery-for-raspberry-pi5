#!/usr/bin/env python3
"""build_pdf.py - turn the HTML guide into a PDF whose copy icons still work.

How it works
  1. Copy the guide, replacing every <button class="copy" data-copy="CMD"> with a
     link to https://pdfcopy.invalid/N. Chrome keeps links when it prints, so each
     copy icon arrives in the PDF as a link with an exact rectangle.
  2. Print that copy to PDF with headless Google Chrome (real, selectable text;
     the guide's internal #links become clickable PDF links; headings become bookmarks).
  3. With PdfCraft's command-line tool, replace each marker link with an invisible
     push button over the icon. Clicking it runs JavaScript that opens a small box
     with the command already selected: press Ctrl+C, then Esc.
     Viewers that ignore PDF JavaScript (Evince/Document Viewer, Okular) do nothing
     on click; there the command text can still be selected and copied normally.

Usage
  python3 build_pdf.py guide.html [out.pdf]
  CHROME=/path/to/chrome   (default: first of google-chrome, chromium, brave-browser found;
                            on Windows, the installed Chrome, Brave or Edge)
  PDFCRAFT_CLI=/path/to/pdfcraft-cli   (default: ~/my-apps/pdfcraft-cli/pdfcraft-cli;
                            on Windows, C:\\Program Files\\PdfCraft\\pdfcraft-cli.exe)
"""
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

if len(sys.argv) < 2:
    raise SystemExit("usage: build_pdf.py guide.html [out.pdf]")
SRC = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(SRC)[0] + ".pdf")
WIN = os.name == "nt"
PF = os.environ.get("ProgramFiles", r"C:\Program Files")
CLI = os.environ.get("PDFCRAFT_CLI") or (os.path.join(PF, "PdfCraft", "pdfcraft-cli.exe") if WIN
                                         else os.path.expanduser("~/my-apps/pdfcraft-cli/pdfcraft-cli"))
WIN_BROWSERS = [os.path.join(base, rel)
                for rel in (r"Google\Chrome\Application\chrome.exe",
                            r"BraveSoftware\Brave-Browser\Application\brave.exe",
                            r"Microsoft\Edge\Application\msedge.exe")
                for base in (PF, os.environ.get("ProgramFiles(x86)", ""), os.environ.get("LOCALAPPDATA", "")) if base]
CHROME = os.environ.get("CHROME") or (WIN and next((b for b in WIN_BROWSERS if os.path.isfile(b)), None)) or next(
    (b for b in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "brave-browser")
     if shutil.which(b)), "google-chrome")
MARK = "https://pdfcopy.invalid/"

# Print-only look for the copy icons (the HTML's own buttons are hidden in print).
PRINT_CSS = """
<style>
a.pcopy{display:inline-block;font:13px/1 system-ui,sans-serif;color:#33415c;background:#f4f6fb;
  border:1px solid #9aa7bd;border-radius:4px;padding:1px 4px;margin-left:6px;text-decoration:none;
  vertical-align:baseline}
pre.term a.pcopy{background:#2a3242;color:#cdd6e6;border-color:#4a566e}
@media print{ a.pcopy{display:inline-block} h1,h2,h3,figcaption{break-after:avoid}
  pre{white-space:pre-wrap;overflow-wrap:anywhere;overflow:visible} }
</style>
"""


def step(msg):
    print(f"[build_pdf] {msg}", flush=True)


def make_print_html(src_html):
    commands = []

    def repl(m):
        cmd = html.unescape(m.group(1))
        commands.append(cmd)
        n = len(commands)
        return (f'<a class="pcopy" href="{MARK}{n}" title="Copy command">'
                f'{m.group(2)}</a>')

    out = re.sub(r'<button class="copy"[^>]*?data-copy="([^"]*)"[^>]*>(.*?)</button>',
                 repl, src_html, flags=re.S)
    out = out.replace("</head>", PRINT_CSS + "</head>", 1)
    return out, commands


def chrome_print(html_path, pdf_path):
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
           "--generate-pdf-document-outline", f"--print-to-pdf={pdf_path}",
           pathlib.Path(html_path).as_uri()]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)


def pdfcraft(steps, workdir):
    path = os.path.join(workdir, "steps.json")
    with open(path, "w") as f:
        json.dump(steps, f)
    r = subprocess.run([CLI, "run", "--script", path, "--root", workdir, "--report"],
                       capture_output=True, text=True, encoding="utf-8", timeout=600)
    # the report is one JSON document, possibly followed by an error line
    report, _ = json.JSONDecoder().raw_decode(r.stdout)
    if not report.get("ok"):
        bad = [s for s in report["steps"] if s.get("status") != "ok"]
        raise SystemExit(f"PdfCraft step failed: {json.dumps(bad)[:800]}")
    return report


def main():
    if not os.access(CLI, os.X_OK):
        raise SystemExit(f"pdfcraft-cli not found at {CLI} (set PDFCRAFT_CLI)")
    with open(SRC, encoding="utf-8") as f:
        src = f.read()
    title = html.unescape(re.search(r"<title>(.*?)</title>", src, re.S).group(1).strip())

    with tempfile.TemporaryDirectory() as work:
        step("1/4 marking copy icons")
        printable, commands = make_print_html(src)
        hp = os.path.join(work, "print.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(printable)
        step(f"    {len(commands)} copy icons")

        step("2/4 printing with headless Chrome")
        raw = os.path.join(work, "raw.pdf")
        chrome_print(hp, raw)

        step("3/4 reading link positions with PdfCraft")
        rep = pdfcraft([{"tool": "doc_open", "args": {"path": raw}},
                        {"tool": "link_list", "args": {"doc": 1}}], work)
        links = rep["steps"][1]["result"][0]["links"]
        markers = [l for l in links if l.get("url", "").startswith(MARK)
                   and l["rect"][2] > l["rect"][0] and l["rect"][3] > l["rect"][1]]
        found = {int(l["url"][len(MARK):]) for l in markers}
        missing = sorted(set(range(1, len(commands) + 1)) - found)
        if missing:
            step(f"    WARNING: {len(missing)} icons got no link (e.g. {missing[:5]})")

        step(f"4/4 adding {len(markers)} copy buttons")
        steps = [{"tool": "doc_open", "args": {"path": raw}}]
        # delete marker links from the highest index down, so earlier indexes stay valid
        for l in sorted(markers, key=lambda l: (l["page"], l["index"]), reverse=True):
            steps.append({"tool": "link_delete", "args": {"doc": 1, "page": l["page"], "index": l["index"]}})
        for l in markers:
            n = int(l["url"][len(MARK):])
            cmd = commands[n - 1]
            name = f"copy{n}"
            js = ("app.response({cQuestion:%s,cTitle:%s,cDefault:%s});" % (
                json.dumps("The command is selected. Press Ctrl+C to copy it, then Esc."),
                json.dumps("Copy command"), json.dumps(cmd)))
            steps += [
                {"tool": "form_add_field", "args": {"doc": 1, "page": l["page"], "type": "button",
                                                    "name": name, "rect": l["rect"]}},
                {"tool": "form_set_props", "args": {"doc": 1, "field": name, "tooltip": "Copy: " + cmd,
                                                    "appearance": {"border": "none", "fill": "none"}}},
                {"tool": "form_set_actions", "args": {"doc": 1, "field": name, "actions": [
                    {"trigger": "mouse_up", "javascript": js}]}},
            ]
        steps += [
            {"tool": "doc_set_info", "args": {"doc": 1, "key": "Title", "value": title}},
            {"tool": "doc_initial_view", "args": {"doc": 1, "navigation": "bookmarks"}},
            {"tool": "doc_save", "args": {"doc": 1, "path": os.path.join(work, "final.pdf")}},
        ]
        pdfcraft(steps, work)
        shutil.copyfile(os.path.join(work, "final.pdf"), OUT)
    step(f"done: {OUT}")


if __name__ == "__main__":
    main()
