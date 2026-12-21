# 验收记录

本轮：2026-12-21，逐步运行与界面精简。前一轮验收记录保存在 [历史快照](evidence/first-web-checklist.md)，原tests.log、browser.json与web前缀截图保留。以下是当前版本验证，不以旧结果代替新测试。

- [x] AC00：2026-12-21，四文档与脚本检查5个规定板块、12条规则、13个AC/checklist对应，原用户PDF保留。证据 `evidence/step-planning-check.txt`。
- [x] AC01：2026-12-21，Chrome159.0.8154.108实测1440×1120/390×844，无页面横向溢出，树适应宽高，键盘切换与缩进通过，0外部资源/控制台错误；AI目视截图。证据 `step-browser.json`、`step-ast.png`、`step-mobile.png`。
- [x] AC02：2026-12-21，真实Token/AST/IR断言通过；Token阶段ZIP5个文件、IR阶段10个文件，zipfile CRC均None，源码与本次IR一致。证据 `step-tests.log` 的test_ac02、`step-browser.json`；可重建ZIP在out/browser/step-tokens.zip与step-ir.zip。
- [x] AC03：2026-12-21，生成API与浏览器生成/报告/下载通过；报告统计和完整demo六类语句断言通过。证据 `step-tests.log` 的test_ac03、`step-generator.png`、`step-browser.json`。
- [x] AC04：2026-12-21，Docker clang16.0.6，O0/O2各逐步执行四阶段，输入5均输出15、120、1，退出0；缺clang在第四步提示并保留Token/AST/IR。证据 `step-tests.log` 的两个test_ac04、`step-output.png`。
- [x] AC05：2026-12-21，L001/P001/S001分别在词法/语法/IR阶段停止并显示行列；修改内容立即清空，编译期间旧响应丢弃。证据test_ac05、test_ac11_error_stops_at_its_stage、`step-browser.json`。
- [x] AC06：2026-12-21，完整91项，0失败/0错误/0跳过，49.844秒，退出0；Docker web重启后浏览器全部检查通过，原CLI回归包含在全量测试。证据 `step-tests.log`、`step-browser.json`；Dockerfile/原compiler配置未改。
- [x] AC07：2026-12-21，原HTTP边界/路径/Origin/并发检查、运行超时/输出限制和后续恢复全部通过。证据 `step-tests.log` 的5个test_ac07；没有新增回退或重试层。
- [x] AC08：保留2026-12-21前一轮复核结果，课程PDF和正式报告未改。证据 `requirements-review.md`、grammar-comparison/git-summary/github-summary.json；复核表同步了本轮交互，PPT等课程待补项仍未写成完成。
- [x] AC09：2026-12-21，README/runbook与四文档同步逐步运行，追加新交接，README本地链接存在、git diff --check无输出。分支main/HEAD f108c92，未创建提交/推送。证据 `doc/handoffs/2026-12-21-task1-step-workbench.md`。
- [x] AC10：2026-12-21，使用humanizer-zh通读两页及状态文案，去掉营销标题、指南说明、重复统计与流程、无用注解，错误直接显示原因。证据 `step-browser.json` 与页面截图。
- [x] AC11：2026-12-21，四次点击分别只产生Token/AST/IR/执行；mock记录前三步lexer/parser/IR各调用一次，limited_run直到第四步才调用2次（构建、执行）。浏览器验证旋转/对勾/当前/错误图标、图标继续与回看、产物累计、编辑重启。证据3个test_ac11用例、`step-browser.json`、`step-running.png`、`step-tokens.png`。
- [x] AC12：2026-12-21，实际DOM只有2个导航页、生成页1个规则面板、2个下载链接，无指南/统计卡/重复流程；切换规则、生成、报告、下载均实测。证据 `step-generator.png`、`step-browser.json`。

## 可复制复核命令

PowerShell7，工作目录如下；前置Docker Desktop Linux引擎，浏览器脚本前置本机Chrome、web服务和runbook所列Playwright安装。命令均已实测。

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
docker compose run --rm -T compiler test
```

对应AC02–AC07/AC11及既有算法/CLI回归，应看到 `Ran 91 tests` / `OK`，无skipped/FAILED。

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
docker compose run --rm -T compiler test -p test_web.py
```

网页后端14项，逐项名称标明对应AC；AC11的3个用例单独验证阶段边界、会话替换和错误停止。

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
node scripts/check_web.cjs
```

对应AC01–AC05/AC10–AC12，应输出浏览器版本、backend true、7条检查结果并退出0，更新step前缀截图/JSON。

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
git diff --check
git status --short --branch
```

对应AC09，前者无输出，后者仍为main及本轮工作区改动、原用户PDF。课程最终人工验收不在这些自动检查范围内。
