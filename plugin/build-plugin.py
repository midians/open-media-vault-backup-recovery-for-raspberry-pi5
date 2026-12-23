#!/usr/bin/env python3
"""Build the openmediavault plugin package from this repository into dist/.

Needs only Python 3, so it runs on Linux, Windows and Mac. No root needed.
SPDX-License-Identifier: MIT
"""
import hashlib, io, pathlib, re, tarfile, time

here = pathlib.Path(__file__).resolve().parent
root = here.parent
name = "openmediavault-raspi5-whole-disk-backup-and-recovery-tool"
src = here / name


def text(path):
    return path.read_bytes().replace(b"\r\n", b"\n")   # Linux needs LF line endings


def tar(files):
    """files: (path in the package, contents, mode). Parent folders are added; root owns everything."""
    raw, seen = io.BytesIO(), set()
    with tarfile.open(fileobj=raw, mode="w:xz", format=tarfile.GNU_FORMAT) as archive:
        def add(path, data=None, mode=0o755):
            item = tarfile.TarInfo(path)
            item.mode, item.mtime, item.uname, item.gname = mode, int(time.time()), "root", "root"
            if data is None:
                item.type = tarfile.DIRTYPE
                archive.addfile(item)
            else:
                item.size = len(data)
                archive.addfile(item, io.BytesIO(data))
        add("./")
        for path, data, mode in sorted(files):
            parts = path.split("/")[:-1]
            for n in range(1, len(parts) + 1):
                folder = "/".join(parts[:n])
                if folder not in seen:
                    seen.add(folder)
                    add("./" + folder + "/")
            add("./" + path, data, mode)
    return raw.getvalue()


control = text(src / "DEBIAN/control").decode()
version = re.search(r"^Version: (\S+)$", control, re.M)[1]
data = [("usr/sbin/" + t, text(root / "tools" / t), 0o755) for t in ("raspi5-omv-image", "raspi5-omv-health")]
data += [("usr/share/doc/%s/copyright" % name, text(root / "LICENSE"), 0o644)]
data += [(p.relative_to(src).as_posix(), text(p), 0o644) for p in (src / "usr").rglob("*") if p.is_file()]
meta = [("control", control.encode(), 0o644), ("triggers", text(src / "DEBIAN/triggers"), 0o644),
        ("postinst", text(src / "DEBIAN/postinst"), 0o755), ("postrm", text(src / "DEBIAN/postrm"), 0o755)]

out = b"!<arch>\n"
for member, body in (("debian-binary", b"2.0\n"), ("control.tar.xz", tar(meta)), ("data.tar.xz", tar(data))):
    out += f"{member:<16}{int(time.time()):<12}{0:<6}{0:<6}{100644:<8}{len(body):<10}`\n".encode()
    out += body + b"\n" * (len(body) & 1)
(root / "dist").mkdir(exist_ok=True)
deb = root / "dist" / f"{name}_{version}_all.deb"
deb.write_bytes(out)
line = f"{hashlib.sha256(out).hexdigest()}  {deb.name}\n"
(root / "dist/SHA256SUMS").write_bytes(line.encode())
print(line, end="")
