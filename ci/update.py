"""Replay reviewed frontend changes on a stable T3 tree, then merge J3 UI updates."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
T3 = "pingdotgg/t3code"
J3 = "jeremy-prt/j3-code"
MAPPED = {
    "j3/themes/j3-verre.json": "apps/web/src/components/j3/j3Glass.json",
    "j3/themes/j3.json": "apps/web/src/components/j3/j3Theme.json",
    "j3/settings/client-settings.json": "apps/web/src/components/j3/client-settings.json",
}
NATIVE = {"j3/patch-desktop.mjs", "j3/terminal.zsh"}


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args])


def version(tag):
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError(f"Expected a stable version, got {tag!r}")
    return tuple(map(int, tag[1:].split(".")))


def select(old, release, t3, j3):
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or version(tag) < version("v"+old["version"]):
        raise ValueError("Refusing a draft, prerelease or downgrade")
    if tag == "v"+old["version"] and old["t3"] != t3:
        raise ValueError("Existing T3 tag changed commit")
    if not all(re.fullmatch("[a-f0-9]{40}", sha) for sha in (t3, j3)):
        raise ValueError("Invalid source revision")
    return dict(version=tag[1:], t3=t3, j3=j3)


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", "repos/"+path]))


def detect():
    old = json.loads((ROOT / "sources.json").read_text())
    release = api(T3+"/releases/latest")
    tag = release["tag_name"]
    version(tag)
    ref = api(T3+"/git/ref/tags/"+tag)["object"]
    if ref["type"] == "tag":
        ref = api(T3+"/git/tags/"+ref["sha"])["object"]
    if ref["type"] != "commit":
        raise ValueError("Expected commit")
    new = select(old, release, ref["sha"], api(J3+"/commits/j3")["sha"])
    published = json.loads((ROOT / "published.json").read_text())
    label = f'v{new["version"]}-glass.{new["j3"][:12]}'
    if new == published:
        print("Up to date.")
        return
    repo = os.environ["GITHUB_REPOSITORY"]
    releases = subprocess.check_output(["gh", "api", "--paginate", f"repos/{repo}/releases?per_page=100",
                                         "--jq", ".[].tag_name"], text=True)
    if label in releases.splitlines():
        print("Already prepared", label)
        return
    print("Preparing", label, new)
    (Path(os.environ["RUNNER_TEMP"]) / "target.json").write_text(json.dumps(new, indent=2)+"\n")
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print(f'tag={label}\nversion={new["version"]}', file=out)


def fetch(repo, origin, ref):
    check = subprocess.run(["git", "-C", repo, "cat-file", "-e", ref+"^{commit}"],
                           stderr=subprocess.DEVNULL)
    if check.returncode:
        spec = ref+":"+ref if ref.startswith("refs/tags/") else ref
        git(repo, "fetch", "--quiet", "--no-tags", "--depth=1", f"https://github.com/{origin}.git", spec)
    return git(repo, "rev-parse", ref+"^{commit}").decode().strip()


def apply(repo, patch, source):
    if not patch:
        return
    proc = subprocess.run(["git", "-C", repo, "apply", "--3way", "--index", "--whitespace=nowarn", "-"],
                          input=patch, stderr=subprocess.PIPE)
    if proc.returncode:
        conflicts = git(repo, "diff", "--name-only", "--diff-filter=U").decode()
        raise RuntimeError(f"Review {source} integration before release\n{conflicts}\n"
                           + proc.stderr.decode(errors="replace")[-2500:])


def markers(repo, j3):
    checklist = git(repo, "show", j3+":j3/A-GARDER.md").decode()
    count, missing = 0, []
    for line in checklist.splitlines():
        parts = [x.strip() for x in re.split(r"(?<!\\)\|",line)[1:-1]]
        if len(parts) != 3 or not parts[1].startswith("`"):
            continue
        file = parts[1].strip("`")
        if file in NATIVE:
            continue
        marker = parts[2].strip("`").replace(r"\|", "|")
        path = MAPPED.get(file, file)
        if not path.startswith("apps/web/") or ".." in Path(path).parts:
            raise ValueError(f"Review new checklist scope: {path}")
        if marker.encode() not in git(repo, "show", ":"+path):
            missing.append(parts[0])
        count += 1
    if count < 160 or missing:
        raise RuntimeError(f"J3 checklist ({count} frontend entries) needs review: {missing}")
    print(f"Verified {count} frontend markers from J3")


def integrate(repo, old, new, patch):
    # Use an ephemeral checkout only. Fetch both preimages so three-way merges
    # can recover from upstream movement without accepting conflict markers.
    for pin in (old, new):
        fetch(repo, T3, pin["t3"])
        fetch(repo, J3, pin["j3"])
    git(repo, "checkout", "-q", "--detach", new["t3"])
    apply(repo, patch, "T3")
    overlay = ROOT / "overlay"
    assets = [p.relative_to(overlay).as_posix() for p in overlay.rglob("*") if p.is_file()]
    for name in assets:
        path = repo / name
        if path.resolve() != path:
            raise ValueError(name)
        shutil.copyfile(overlay / name, path)
    git(repo, "add", "--", *assets)
    if old["j3"] != new["j3"]:
        # Only take files actually customized in the fork relative to its own
        # T3 base. Otherwise a J3 rebase could import unrelated desktop code.
        paths = set()
        for pin in (old, new):
            base = git(repo, "show", pin["j3"]+":j3/BASE").decode().strip()
            if version(base) > version("v"+new["version"]):
                raise ValueError("J3 targets a newer T3 than the selected stable release")
            sha = pin["t3"] if base == "v"+pin["version"] else fetch(repo, T3, "refs/tags/"+base)
            files = git(repo, "diff", "--name-only", "--no-renames", "-z", sha, pin["j3"],
                        "--", "apps/web", "pnpm-lock.yaml").decode().split("\0")
            paths.update(f for f in files if f)
        if paths:
            delta = git(repo, "--literal-pathspecs", "diff", "--binary", "--no-renames",
                        old["j3"], new["j3"], "--", *sorted(paths))
            apply(repo, delta, "J3 web")
        for src, dest in MAPPED.items():
            delta = git(repo, "-c", "diff.mnemonicPrefix=false", "diff", "--binary",
                        old["j3"], new["j3"], "--", src)
            delta = delta.replace(("a/"+src).encode(), ("a/"+dest).encode(), 2)
            delta = delta.replace(("b/"+src).encode(), ("b/"+dest).encode(), 2)
            apply(repo, delta, src)
    markers(repo, new["j3"])
    for path in assets:
        if git(repo, "show", ":"+path) != (overlay / path).read_bytes():
            raise RuntimeError("Review changed branding asset "+path)
    return git(repo, "-c", "diff.mnemonicPrefix=false", "diff", "--cached", "--binary",
               "--full-index", "--no-renames", new["t3"], "--", ".", *[":(exclude)"+p for p in assets])


def prepare():
    temp = Path(os.environ["RUNNER_TEMP"])
    old = json.loads((ROOT / "sources.json").read_text())
    new = json.loads((temp / "target.json").read_text())
    repo = temp / "source"
    repo.mkdir()
    git(repo, "init", "-q")
    patch = integrate(repo, old, new, (ROOT / "frontend.patch").read_bytes())
    (ROOT / "frontend.patch").write_bytes(patch)
    shutil.copyfile(temp / "target.json", ROOT / "sources.json")
    git(repo, "checkout-index", "--all", "--prefix="+str(temp / "build")+"/")


if __name__ == "__main__":
    {"detect": detect, "prepare": prepare}[sys.argv[1]]()
