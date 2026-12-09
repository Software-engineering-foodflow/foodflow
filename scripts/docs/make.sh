#!/bin/bash
# 用法：make.sh config.json out（不含副檔名）
# 兩次產生：第一次轉 PDF 找每個標題的頁碼，第二次把頁碼填進目錄。
set -e
CFG=$1; OUT=$2
D=$(cd "$(dirname "$0")" && pwd)
python3 "$D/docbuild.py" "$CFG" "$OUT.pass1.docx" >/dev/null
soffice --headless --convert-to pdf --outdir "$(dirname "$OUT")" "$OUT.pass1.docx" >/dev/null 2>&1
python3 - "$OUT.pass1.pdf" "$OUT.pass1.docx.heads.json" "$OUT.pages.json" <<'PY'
import json, re, subprocess, sys
pdf, heads_f, out = sys.argv[1:]
heads = json.load(open(heads_f, encoding="utf-8"))
n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
norm = lambda s: re.sub(r"\s+", "", s)
texts = [None] + [[norm(l) for l in subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), "-layout", pdf, "-"],
         capture_output=True, text=True).stdout.splitlines()] for p in range(1, n + 1)]
# 目錄頁（有點線）之後才開始找；依序往後找，避免同名小標題對錯頁
def is_toc(p):
    return sum(1 for l in texts[p] if "…" in l or "....." in l) >= 3
cur = 2
while cur <= n and (is_toc(cur) or not any(l.startswith(norm(heads[0])) for l in texts[cur])):
    cur += 1
pages = []
for h in heads:
    t = norm(h)
    p = cur
    while p <= n and not any(l.startswith(t) for l in texts[p]):
        p += 1
    if p > n:
        p = cur
    pages.append(p); cur = p
json.dump(pages, open(out, "w"), ensure_ascii=False)
print("pages", n)
PY
python3 "$D/docbuild.py" "$CFG" "$OUT.docx" "$OUT.pages.json" >/dev/null
soffice --headless --convert-to pdf --outdir "$(dirname "$OUT")" "$OUT.docx" >/dev/null 2>&1
rm -f "$OUT.pass1.docx" "$OUT.pass1.pdf" "$OUT.pass1.docx.heads.json" "$OUT.docx.heads.json" "$OUT.pages.json"
pdfinfo "$OUT.pdf" | grep Pages
