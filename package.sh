#!/usr/bin/env bash
# Run with the root of the patched and built T3 Code checkout.
set -euo pipefail
source_root=$(realpath "${1:?Provide the path to the patched checkout}")
web=$source_root/apps/web
out=$(cd "$(dirname "$0")" && pwd)
name=$(python3 "$out/ci/render.py" filename)
test -s "$web/dist/index.html" && test -s "$web/dist/third-party-licenses.json" || exit 1
stage=$(mktemp -d)
trap 'rm -rf -- "$stage"' EXIT
dist=$stage/dist
for input in "$web/dist" "$source_root/LICENSE" "$web/node_modules/@phosphor-icons/react/LICENSE"; do
  [[ $(realpath "$input") == "$source_root/"* ]] || exit 1
done
test -z "$(find "$web/dist" ! -type f ! -type d -print -quit)"
mkdir "$dist"
cp -R "$web/dist/." "$dist/"
cp "$out/NOTICE.txt" "$dist/NOTICE.txt"
{
  cat "$source_root/LICENSE"
  printf '\n@phosphor-icons/react\n\n'
  cat "$web/node_modules/@phosphor-icons/react/LICENSE"
} > "$dist/LICENSE.txt"
(cd "$dist" && zip -q -1 -X -r "$stage/$name" . -x '*.map' '.well-known/*')
python3 "$out/check-zip.py" "$stage/$name"
python3 - "$dist" "$stage/$name" <<'PY'
from pathlib import Path
import zipfile,sys
root=Path(sys.argv[1])
with zipfile.ZipFile(sys.argv[2]) as z:
    files={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()
           and p.suffix!='.map' and p.relative_to(root).parts[0] not in {'.well-known'}}
    assert files=={e.filename for e in z.infolist() if not e.is_dir()}
    for name in files:
        assert z.read(name)==(root/name).read_bytes(),name
    print(len(files),'distribution files match')
PY
(cd "$stage" && sha256sum "$name" > "$name.sha256")
mv "$stage/$name" "$stage/$name.sha256" "$out/"
cat "$out/$name.sha256"
