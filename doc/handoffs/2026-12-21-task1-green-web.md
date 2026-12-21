# 任务交接：绿色演示网页与期末要求复核

时间：2026-12-21；分支main；HEAD `f108c92022ab0ae7cb5befbdd1dc79696759a407`。本轮未创建提交、标签、PR或推送；以下为工作区快照，接续前重新检查Git与服务状态。

## 已完成

- 新增 `minic/web.py`，标准库HTTP服务封装原生成器/编译器CLI；独立临时目录，结构化产物/错误，clang可用时实际运行。
- `web/`：浅绿色中文实验台，编辑/打开/保存源码、Token筛选、SVG树缩放/适应画布/定位、原始/优化IR/汇编、stdin、优化选项、运行输出、ZIP导出；分析器生成页提供规则/真实统计/报告/独立分析器下载。
- 用户追加要求使用humanize：采用可用的humanizer-zh，三个页面改成自然口语，移除自证标签、口号和泛泛防御文案。
- `compose.yaml`新增web，`scripts/container.py`新增web命令；原compiler禁网配置保留。README更新网页入口和当前复核链接，新增SOURCE_BASELINE修复原断链并记录本轮实际AI用途。
- 建立project-config、task1四文档/运行说明/课程复核表，保留原历史验证和Word/PDF。

## 已验证与证据

- Docker构建成功，容器Python3.13.7 / Debian clang16.0.6。
- 全量88项（原77+新11），0失败/0错误/0跳过，51.704秒；`doc/task1/evidence/tests.log`。
- stage13通过；原CLI demo输入5，输出15、120、1，退出0；`evidence/demo.log`。
- Chrome159.0.8154.108，Playwright1.66.1，桌面1440×1120和390×844；测试编译、AST可见/画布高度、记号筛选、ZIP、错误/过期状态、请求期间编辑、O0/O2运行、生成报告、键盘操作，无外部资源请求/控制台错误。证据browser.json与4张PNG；截图由AI审阅，非用户独立验收。
- PDF附录37条文法与仓库逐条一致，GitHub确认9个PR均已合并、普通Issue查询0项；真实快照在grammar-comparison、git-summary、github-summary三个JSON。

## 当前环境与演示入口

Docker Desktop Linux引擎已启动，本任务创建的 `minic-course-web-1` 保持运行，地址 http://127.0.0.1:8080 。源码只读挂载；网页临时产物不持久化，需用导出ZIP保存。停止本任务服务可在仓库运行 `docker compose stop web`，不停止其他项目容器。

浏览器开发测试依赖位于忽略的 `out/browser/`，pypdf阅读工具在 `out/tools/`；不是业务依赖。宿主Python直接启动受本轮工具沙箱临时目录权限影响，完整网页和运行都在Docker中验证。

## 仍需团队收尾

本任务“网页与复核”完成，课程最终交付尚未齐备：

1. 制作并排练答辩PPT，四位成员准备算法解释和手推。
2. 将Contributors/活跃度、Commit、分工/进度、PR及真实审核反馈截图嵌入Word/PDF，原报告第10–11页仍为待补状态。
3. 核实历史实现来源/许可与具体GenAI工具，补齐正式报告末尾说明；本轮AI生成网页的事实已记录，不代替成员对核心算法自主实现的确认。
4. 正式报告同步网页设计与本轮测试；在实际答辩电脑核对浏览器与播放，确认教师访问及答辩周周三23:59的实际截止时间后上传CANVAS。

原用户未跟踪文件 `doc/编译原理-期末项目(2026).pdf` 未修改或提交。不要把本地测试统计直接当平台Contributors截图，或将PR合并/简短评论当完整代码审查。

## 文件入口

- `doc/task1/spec.md`、`design.md`、`tasks.md`、`checklist.md`：范围、实现及AC状态。
- `doc/task1/runbook.md`：真实路径的启动/验证命令与运行约束。
- `doc/task1/requirements-review.md`：课程每项要求、页码、证据和缺口。
- `SOURCE_BASELINE.md`：来源与GenAI事实；历史来源待团队核实。
- `tests/test_web.py`、`scripts/check_web.cjs`：API及浏览器复核。
- `doc/task1/evidence/`：本轮日志/JSON/截图；历史doc/evidence和verification.json保留原样。
