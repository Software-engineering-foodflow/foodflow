# 文件 Word／PDF 產生器

把 Markdown 轉成跟期中交件一樣格式的 Word 與 PDF（封面、目錄、標楷體、頁尾「第 X 頁，共 Y 頁」）。

需要 Python 3、`python-docx`、`Pillow`、LibreOffice（`soffice`）與 poppler（`pdftotext`）。Windows 上建議在 WSL 或 Git Bash 執行；中文字型使用標楷體。

```bash
# 在 repo 根目錄
bash scripts/docs/make.sh scripts/docs/f.json docs/project-docs/f-test-report   # 產生 docs/project-docs/f-test-report.docx、.pdf
bash scripts/docs/make.sh scripts/docs/e.json docs/project-docs/e-test-plan
bash scripts/docs/make.sh scripts/docs/c.json docs/project-docs/c-software-design
bash scripts/docs/make.sh scripts/docs/a.json docs/project-docs/a-project-management
```

改內容時改 Markdown 再重跑，不要直接改 Word。`*.json` 設定封面標題、日期與要合併的檔案。
