"""Check the release layout and look for accidental private build artifacts."""
import json
from pathlib import PurePosixPath
import re
import stat
import sys
import zipfile

PRIVATE = re.compile(
    rb"/home/[a-zA-Z0-9_-]{1,64}/\.local/opt/|\.tail[a-z0-9]+\.ts\.net"
    rb"|github_pat_[a-zA-Z0-9_]{30}|ghp_[a-zA-Z0-9]{36}"
    rb"|-----BEGIN (RSA |OPENSSH )?PRIVATE KEY-----"
)

with zipfile.ZipFile(sys.argv[1]) as archive:
    names = archive.namelist()
    assert len(set(x.casefold() for x in names)) == len(names)
    for info in archive.infolist():
        name = info.filename
        path = PurePosixPath(name)
        assert not path.is_absolute() and ".." not in path.parts, name
        assert not re.search(r'[\\:*?"<>|]|\.map$', name), name
        assert not stat.S_ISLNK(info.external_attr >> 16), name
        assert not PRIVATE.search(archive.read(name).replace(b"https://machine.tailnet.ts.net", b"")), name
    assert b"<title>J3 Glass" in archive.read("index.html"), "J3 Glass launch title missing"
    assert json.loads(archive.read("manifest.webmanifest"))["name"] == "J3 Glass"
    assert {"LICENSE.txt", "third-party-licenses.json", "NOTICE.txt"} <= set(names)
    print("Public ZIP checks passed")
