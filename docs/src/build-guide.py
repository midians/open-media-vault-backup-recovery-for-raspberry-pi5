#!/usr/bin/env python3
"""Build docs/user-guide.html (one file, pictures included) and docs/user-guide.pdf from user-guide.html here.

The PDF needs Google Chrome, Chromium, Brave or Edge, plus PdfCraft for its copy buttons (see build_pdf.py).
Run "build-guide.py html" to build only the HTML.
The quick guide has no separate source: edit docs/quick-guide.html, then run build_pdf.py on it.
SPDX-License-Identifier: MIT
"""
import base64, html, pathlib, re, subprocess, sys, tempfile

here = pathlib.Path(__file__).resolve().parent
docs = here.parent


def picture(m):
    return "data:image/jpeg;base64," + base64.b64encode((docs / "images" / (m[1] + ".jpg")).read_bytes()).decode()


source = (here / "user-guide.html").read_text("utf-8")
page = re.sub(r"\{\{IMG:([\w-]+)\}\}", picture, source)
(docs / "user-guide.html").write_bytes(page.encode())
print("built user-guide.html")

if sys.argv[1:] != ["html"]:
    # The HTML adds its copy buttons with a script. The PDF needs them in the page itself.
    icon = re.search(r"var icon = '(<svg.*?</svg>)'", source)[1]

    def button(m):
        command = html.unescape(re.sub(r"<[^>]+>", "", m[1]))
        return m[0] + '<button class="copy" data-copy="%s">%s</button>' % (html.escape(command), icon)

    page = re.sub(r"<script>.*?</script>", "", page, flags=re.S)
    page = re.sub(r"<pre><code>((?:(?!</code>).)*)</code></pre>", button, page, flags=re.S)
    page = page.replace("</style>", ".cmd a.pcopy{position:absolute;right:.5rem;bottom:.45rem;background:#2a3242;"
                        "color:#cdd6e6;border-color:#4a566e}a.pcopy svg{width:12px;height:12px}"
                        "@media print{.cmd pre{padding-right:3.2rem}}</style>", 1)
    with tempfile.TemporaryDirectory() as work:
        printable = pathlib.Path(work) / "user-guide.html"
        printable.write_bytes(page.encode())
        subprocess.run([sys.executable, str(here / "build_pdf.py"), str(printable), str(docs / "user-guide.pdf")], check=True)
