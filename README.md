# ResearchAgent · Evidence tables

English / [简体中文](#简体中文) · [See a generated comparison](comparison.md)

Which evaluation did each paper use? What did the reader leave out? This offline Python tool puts matching sections side by side. Every excerpt points back to a line in the **notes**. Missing sections remain visible.

### Try it with Python 3.10+

```sh
python compare.py examples
python compare.py examples --topics Method Limitations --json
python -m unittest -v
```

Use a relative folder with two or more UTF-8 Markdown files. The parser reads exact level-two headings, ignoring case and extra spaces. Any new heading ends the section. Fenced code is skipped. Save the table at the project root so relative links work. JSON retains raw lines and a SHA-256 digest of each input file for version checks.

The two examples are fictional. This AI-generated learning prototype uses deterministic extraction. PDF parsing, autonomous planning and verification against original papers are outside the current version.

### 简体中文

[查看对比表](comparison.md) · [查看两份虚构笔记](examples)

在仓库根目录运行上面的命令。表格中点击数字即可回到笔记对应行。缺失表示笔记没记这项，不能据此推断原论文没有做实验。

**接手练习**　在本机创建 notes 文件夹，放入两篇 Markdown 笔记，使用二级标题“方法”“评估”“局限”。运行 `python compare.py notes --topics 方法 评估 局限`。删掉一项后重新比较，再用 `--json` 确认只有改动过的文件摘要变化。不要把私人笔记提交到公开仓库。

当前是 AI 生成的规则提取原型，尚未接入大模型或 PDF 解析。引用定位到笔记，核查论文结论还需阅读原文。
