# 交接：收尾 Word 报告与 16 页答辩 PPT

日期：2026-12-21，基于 `upstream/main` (`b7e43a9`) 新建分支 `report-and-ppt`。

## 本次交付

1. **程序设计文档（仅 Word）**：`doc/Program_Design.docx`（由 `doc/task2/build_report.py` 生成）
   - A4 排版，含封面、成员分工表、自动目录、7 大章节、12 张表格、15 张实拍截图与 13 条可点击链接。
   - 补齐 GitHub Contributors 贡献者统计截图（`doc/task2/evidence/contributors.png`），以 B3 (#7)、C3 (#8)、D3 (#9) PR 截图、Commit 历史截图及 `doc/team/` 目录截图作为完整协作证据。
   - 清理不适合提交的内部审核提醒与 AI 套话，历史旧版 `doc/Program_Design.pdf` 归档至 `doc/task2/source/Program_Design-20261220.pdf`。
2. **答辩演示文稿（PPT）**：`doc/minic-compiler-答辩PPT.pptx`（由 `doc/task3/build_ppt.py` 与 `doc/task3/pptx_kit.py` 纯标准库生成）
   - 共 16 页（16:9 宽屏），附每页口语化演讲备注，适配 10 分钟答辩（7 分钟三人主体汇报 + 3 分钟一人实机演示）：
     - Part 1（周禹佟，P01–05）：整体思路、演示例子、词法自动机生成与词法容错；
     - Part 2（徐亦尘，P06–09）：规范 LR(1) 选型、悬空 else 冲突策略、边归约边建树、通用性验证；
     - Part 3（刘夏，P10–14）：语义作用域检查、LLVM IR 与 clang 后端、Docker 与 91 项测试、团队协作与 GenAI 说明；
     - 现场演示（付林轩，P15–16）：四步网页实验台演示路线与收尾问答。
   - 全部 16 页经 CoreGraphics + CoreText 渲染为 1600×900 图像逐页目视检查，排版清爽、无生僻黑话、无遮挡与溢出。

## 复核项

- 自动化测试：核心 77 项 + 网页 14 项共 91 项单元测试全部通过，0 失败、0 错误、0 跳过。
- `git diff --check` 无格式问题，`tests/test_project.py` 标准库与 37 条文法约束继续通过。
- 在演示机打开 `doc/Program_Design.docx` 后右键更新一次目录页码域，并实际播放一遍 `doc/minic-compiler-答辩PPT.pptx` 确认字体显示正常即可上传 CANVAS。
