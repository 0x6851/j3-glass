"""Create release files in the candidate checkout only."""
import json
import os
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]


def filename(pin):
    return f'J3-Glass-{pin["version"]}-{pin["j3"][:12]}.zip'


def rewrite(text, old, new):
    tag = f'v{new["version"]}-glass.{new["j3"][:12]}'
    text = text.replace(old["version"], new["version"])
    text = re.sub(r'J3-Glass-[0-9.]+(?:-[a-f0-9]+)?\.zip', filename(new), text)
    text = re.sub(r'(/releases/(?:tag|download)/|/j3-glass/tree/)v[0-9.]+(?:-glass\.[a-f0-9]+)?',
                  lambda m: m[1]+tag, text)
    for repo, key in [("pingdotgg/t3code", "t3"), ("jeremy-prt/j3-code", "j3")]:
        text = re.sub(repo+r"/tree/[0-9a-f]{40}", repo+"/tree/"+new[key], text)
    return text


def render(root, temp, shots):
    new = json.loads((root / "sources.json").read_text())
    old = json.loads((root / "published.json").read_text())
    for file in ["NOTICE.txt", "README.md", "docs/index.html"]:
        path = root / file
        text = rewrite(path.read_text(), old, new)
        if file.endswith("html") and 'data-src="inbox.png"' not in text:
            text = text.replace('aria-label="Preview theme"', 'aria-label="Preview workspace"')
            text = text.replace('>Opaque</button>', '>Opaque</button>\n'
                                '            <button aria-pressed="false" data-src="inbox.png">Inbox</button>')
            text = text.replace("Project folders on the left, provider usage on the right.",
                                "Switch between project folders and an inbox sorted by urgency.")
            text = text.replace("The sidebar groups threads by repository.",
                                "Projects groups threads by repository. Inbox sorts them into Needs you, "
                                "Done and Already read. With remote machines connected, use Machine clouds "
                                "to show names and choose colors.")
            if 'data-src="inbox.png"' not in text:
                raise ValueError("Review updated screenshot controls")
            with (root / "docs/style.css").open("a") as out:
                out.write("\nli strong{overflow-wrap:anywhere}\n"
                          "@media(max-width:390px){.switch button{width:19vw}}\n")
            js = root / "docs/preview.js"
            js.write_text(js.read_text().replace("shot.alt = button.textContent",
                "shot.alt = button.dataset.src === 'inbox.png' ? "
                "'Inbox with threads sorted by urgency and sample provider usage' : button.textContent"))
        if file == "README.md":
            text = text.replace("The sidebar groups threads by repository.",
                "**Projects** groups threads by repository by default. **Inbox** sorts them into "
                "**Needs you**, **Done** and **Already read**. With remote machines connected, "
                "open **Machine clouds** to choose colors or display machine names.")
        if file != "NOTICE.txt" and f'/{filename(new)}.sha256' not in text:
            raise ValueError(f"Missing checksum link in {file}")
        path.write_text(text)
    for theme in ["glass", "opaque", "inbox"]:
        image, = shots.rglob(f"j3-{theme}-demo.png")
        if image.resolve() != image or not image.is_file() or image.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(image)
        shutil.copyfile(image, root / f"docs/{theme}.png")
    shutil.copyfile(root / "sources.json", root / "published.json")
    (temp / "notes.md").write_text(f"""Unofficial custom frontend for **T3 Desktop {new['version']} only**.

Download **{filename(new)}**, extract it and keep the folder. Save drafts, then use
**Ctrl+K → Custom frontend → Configure… → Browse…** and choose the folder containing index.html.
Trust it only if you are comfortable giving it your Desktop permissions. Restore the bundled frontend before changing T3 versions.

Projects groups threads by repository. Inbox sorts by urgency. Machine clouds lets you show remote names and choose colors.

Built and checked on Linux with Chromium. Windows Desktop testing is pending.
[T3 source](https://github.com/pingdotgg/t3code/tree/{new['t3']}) · [J3 source](https://github.com/jeremy-prt/j3-code/tree/{new['j3']})
""")


if __name__ == "__main__":
    if sys.argv[1] == "filename":
        print(filename(json.loads((ROOT / "sources.json").read_text())))
    elif sys.argv[1] == "candidate":
        temp = Path(os.environ["RUNNER_TEMP"]).resolve()
        render(ROOT, temp, temp / "build/apps/web/src")
    else:
        raise SystemExit("Expected filename or candidate")
