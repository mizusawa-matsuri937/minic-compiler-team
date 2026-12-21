# 交接：逐步运行与精简界面

2026-12-21；分支main，HEAD `f108c92022ab0ae7cb5befbdd1dc79696759a407`。工作区接续前一轮未提交改动；本轮也未提交、推送或创建PR。原用户课程PDF、Word/PDF、历史证据保留。

## 当前行为

- 导航只剩编译实验台与分析器生成，演示指南已删除。
- 每点击一次主按钮或当前阶段图标，依次执行词法、语法、IR、编译运行。已完成图标为对勾，当前阶段突出，运行中旋转，失败感叹号；已完成图标/标签可以回看。
- 后端是真正分阶段，前三阶段分别调用已生成lexer、parser、语义/IR模块；前序算法各一次，最后才调用既有backend构建和运行。API仍为 `/api/compile`，首次带source/stdin/optimization，后续只带session，不再接受旧run参数。
- 当前单人流程保留临时产物供继续使用；新输入/手动重置后的下一次运行、重生成分析器会替换旧流程。页面编辑立即清空显示，旧在途响应丢弃。
- 生成页只有规则切换、生成按钮、报告入口、lexer/parser下载。统计与构造细节在报告中，删除重复流程与统计卡。humanizer-zh已用于收紧文案。

## 结果

- Docker Python3.13.7 / clang16.0.6；14项网页后端测试通过，完整91项0失败/错误/跳过，49.844秒。
- 新3项AC11测试监测算法调用次数、各阶段产物边界、替换会话及错误停止；未弱化原错误、运行或路径检查。
- Chrome159.0.8154.108，桌面1440×1120和390×844。逐步点击、动态图标、部分产物ZIP、O0/O2输入5输出15/120/1、错误、编辑重置、报告下载、键盘和布局均通过；无外部资源/控制台错误。
- Token阶段ZIP5文件，IR阶段10文件，Python zipfile的CRC检查均None。
- AI已查看本轮截图；不代表用户独立审阅。服务保持运行：http://127.0.0.1:8080 ，容器minic-course-web-1；普通页面修改刷新，Python修改重启web。

## 文件与接续

- `minic/web.py`：单流程阶段状态、产物累计和编译运行。
- `web/index.html`、`app.js`、`style.css`：双页面及逐步状态。
- `tests/test_web.py`、`scripts/check_web.cjs`：14项API测试与逐次点击浏览器测试。
- `doc/task1/spec.md`新增R11/R12与AC11/AC12，受影响AC已重新验证；checklist为当前状态，首次网页记录移至evidence/first-web-checklist.md作为历史。
- `doc/task1/evidence/step-tests.log`、`step-browser.json`、六张step前缀截图和step-planning-check.txt是本轮证据；旧88项日志与web前缀截图未覆盖。
- README、runbook和期末复核表已同步逐步操作。课程待补PPT、正式报告协作截图、历史来源/具体GenAI工具等结论仍见requirements-review，不在本次界面改造中冒充完成。

本地复核命令在task1/checklist与runbook中。接续先确认Git状态与Docker服务，不按旧截图或旧88项测试统计推定当前行为。
