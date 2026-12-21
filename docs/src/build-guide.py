#!/usr/bin/env python3
"""Build docs/user-guide.html (one file, pictures included) and docs/user-guide.pdf from user-guide.html here.

The PDF needs Google Chrome or Chromium; without it only the HTML is built.
SPDX-License-Identifier: MIT
"""
import base64, pathlib, re, shutil, subprocess

here = pathlib.Path(__file__).resolve().parent
docs = here.parent


def picture(m):
    return "data:image/jpeg;base64," + base64.b64encode((docs / "images" / (m[1] + ".jpg")).read_bytes()).decode()


page = docs / "user-guide.html"
page.write_text(re.sub(r"\{\{IMG:([\w-]+)\}\}", picture, (here / "user-guide.html").read_text()))
print("built", page.name)
chrome = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser"))), None)
if chrome:
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf=" + str(docs / "user-guide.pdf"), page.as_uri()], check=True, capture_output=True)
    print("built user-guide.pdf")
else:
    print("Chrome or Chromium not found: PDF not built")
