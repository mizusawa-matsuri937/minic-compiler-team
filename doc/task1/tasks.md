# 任务

- [x] T1-00 现状调查与计划。文件：四文档、project-config；规则R09；AC00。2026-12-21完成入口、PDF及Git现状调查，规划检查证据见checklist。
- [x] T1-01 接入真实编译与运行API、Docker入口。文件：minic/web.py、scripts/container.py、compose.yaml；R02–R07；AC02–AC07。2026-12-21，11项网页测试及88项全量回归均通过；Docker服务和构建已核对。
- [x] T1-02 构建绿色演示网页并做浏览器检查。文件：web/；R01–R06；AC01–AC05。2026-12-21，Chrome桌面/390px检查通过，实际编译/执行/导出/错误定位已测，截图见evidence。
- [x] T1-02a 按用户追加要求润色网页文案。文件：web/；R10；AC10。2026-12-21，使用humanizer-zh完成三个页面与状态文案，删除口号、自证标签和泛泛防御说明。
- [x] T1-03 复核期末要求并完成回归与交接。文件：doc/task1/requirements-review.md、evidence、README、handoffs；R08/R09；AC06/AC08/AC09。2026-12-21完成复核、运行说明和交接；PPT/正式报告截图等是已明确列出的课程交付待补项，不是本轮已完成成果。

检查命令在checklist和runbook中集中记录；未验证阶段不勾选。

本轮追加（前述T1-00至T1-03是上一轮已验证快照）：

- [x] T1-04 更新逐步运行计划并复核AC00。文件：任务四文档；R09/R11/R12；AC00。2026-12-21，12条规则与13个AC对应检查通过。
- [x] T1-05 实现逐阶段会话与界面精简。文件：minic/web.py、web/、tests/test_web.py；R02–R07/R10–R12；AC02–AC07/AC10–AC12。2026-12-21，14项网页测试通过，前三步不调用后端，算法各执行一次。
- [x] T1-06 浏览器与回归、文档同步和追加交接。文件：scripts/check_web.cjs、README、runbook、handoffs；R09；AC01/AC06/AC09/AC11/AC12。2026-12-21，91项完整回归和Chrome两种宽度验证通过，文档与交接已同步。

主要复核（PowerShell 7，工作目录已写入；前置Docker Linux引擎与已有镜像；浏览器检查另需runbook中的Chrome/Playwright）：

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
docker compose run --rm -T compiler test
```

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
node scripts/check_web.cjs
```
