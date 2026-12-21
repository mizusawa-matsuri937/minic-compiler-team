# 验收记录

- [x] AC00：2026-12-21，AI检查与脚本比对5个规定板块、10条规则、11个AC和11个checklist项；用户PDF保留。结果 `AC00 PASS`，证据 `evidence/planning-check.txt`；不代表用户人工审阅。
- [x] AC01：2026-12-21，Chrome159.0.8154.108实测1440×1120与390×844，断言SVG可见、画布适应宽高、无页面横向溢出、键盘焦点/切换/缩进、0外部资源请求；AI目视四张截图。证据 `evidence/browser.json`、`web-desktop.png`、`web-mobile.png`。
- [x] AC02：2026-12-21，真实API测试验证属性/行列、AST节点、IR；浏览器导出ZIP，核对提交源码与IR一致；Python `testzip()` 返回None、10个文件。证据 `test_web.WebTests.test_ac02_real_artifacts_and_isolation`、`evidence/browser.json`；原ZIP位于忽略的out/browser/results.zip，可重新生成。
- [x] AC03：2026-12-21，实际重新生成，统计177/48/44、37条原式/38条含增广式、264状态/2冲突；报告ACTION表与下载可用；完整demo AST覆盖六类语句。证据测试日志 `test_ac03_generator_and_full_demo`、`web-generator.png`、`browser.json`。
- [x] AC04：2026-12-21，Docker clang16.0.6下O0/O2实际输出均为15、120、1，退出0；模拟缺clang保留IR且无执行结果。AC04单独筛选2项通过。证据 `tests.log` 的两个test_ac04用例、`web-output.png`、`browser.json`。
- [x] AC05：2026-12-21，API/浏览器逐一输入L001/P001/S001，位置与结果隔离断言通过；源码/输入修改及编译期间修改后标记结果过期、禁止旧结果导出。证据 `tests.log` 中test_ac05、`browser.json`。
- [x] AC06：2026-12-21，Docker全量88项/0失败/0错误/0跳过，51.704秒，退出0；构建成功、stage13通过、CLI demo输入5正确；`up -d --build web`后服务在宿主127.0.0.1:8080，Chrome能打开。证据 `tests.log`、`build.log`、`demo.log`及下方命令。
- [x] AC07：2026-12-21，真实HTTP验证400/403/404/413/429；死循环3秒终止、大量输出被截断终止，后续编译运行输出3；无任意路径读取。证据 `tests.log` 的5个test_ac07用例。
- [x] AC08：2026-12-21，阅读6页课程PDF和12页正式报告，渲染第4页核对词法表；37条文法逐条比较0差异；Git/GitHub真实记录与缺口已分类。证据 `requirements-review.md`、`grammar-comparison.json`、`git-summary.json`、`github-summary.json`。通过的是复核任务，PPT/报告截图等仍待团队补齐。
- [x] AC09：2026-12-21，README本地链接全部存在，运行说明中的构建/启动/筛选命令已原样核对，交接已追加；最终 `git diff --check` 无输出。分支main/HEAD f108c92，改动留在工作区，无本轮提交/推送。证据README、runbook及 `doc/handoffs/2026-12-21-task1-green-web.md`。
- [x] AC10：2026-12-21，按humanizer-zh通读三个页面与状态文案，删除真实性自证、口号、临时路径日志和泛泛防御说明，保留操作指导；浏览器检查删除项未出现。证据 `browser.json` 与网页源码；语言范围完整说明保留在README/runbook。


历史快照；本轮状态以checklist.md为准。
