# 网页运行与复核

所有PowerShell命令均在Windows PowerShell 7、Docker Desktop Linux引擎环境核对。工作目录使用本轮真实路径。浏览器无需联网加载资源；首次构建镜像或安装可选测试工具需要联网。

## 启动网页

已验证：构建日志 `evidence/build.log`，服务在 `127.0.0.1:8080`，容器Python3.13.7 / Debian clang16.0.6。

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
docker compose up -d --build web
docker compose ps web
```

浏览器打开 http://127.0.0.1:8080 。选择「表达式」或「完整演示」，逐次点击主按钮：

| 点击 | 本次执行 | 显示产物 | 下一步 |
| --- | --- | --- | --- |
| 1 | 词法分析 | Token | 语法分析 |
| 2 | 语法分析 | AST | 生成IR |
| 3 | 语义检查、IR生成 | LLVM IR | 编译运行 |
| 4 | clang构建与执行 | 优化IR、汇编、stdout | 重新开始 |

每阶段停止等待下一次点击，前序算法不重跑。完成图标变对勾，当前阶段突出，运行中旋转，出错显示感叹号。当前阶段的图标也可点击运行，已完成阶段点击图标或标签可回看，随时导出当前阶段产物。编辑源码、stdin、优化级别或切换样例会清空流程；「重置」回到词法阶段。「完整演示」输入5，第四步输出15、120、1。

生成页只有规则切换、生成、报告和lexer/parser下载；重新生成会重置当前编译流程。

普通HTML/CSS/JS修改刷新即可；Python服务修改后执行 `docker compose restart web`。页面直接双击打开不会连接API，需要通过上述HTTP地址访问。

可选停止（操作说明，本轮保持服务运行供演示）：

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
docker compose stop web
```

## 宿主Python入口

已验证 `--help`。宿主默认不要求clang，仍可编译到IR；本轮完整编译与执行在Docker中验证。启动时生成器会使用临时目录，关闭服务自动清理。

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
python -B -X utf8 -m minic.web --help
```

启动命令（操作说明；本轮宿主Windows临时目录受执行沙箱限制，长期服务采用Docker）：

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
python -B -X utf8 -m minic.web
```

## 全量测试

已验证：2026-12-21，91项、0失败、0错误、0跳过，49.844秒，退出0，包含原77项与14项网页测试。输出见 `evidence/step-tests.log`；上一轮88项日志保留在tests.log。测试使用独立临时目录，不覆盖正式样例。

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
docker compose run --rm -T compiler test
```

网页API单独复核，已验证14项通过：

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
docker compose run --rm -T compiler test -p test_web.py
```

按AC筛选，已验证 `-k` 方式；共享AC下各断言详见 `tests/test_web.py`：

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
docker compose run --rm -T compiler test -p test_web.py -k ac04
```

AC02对应真实Token/AST/IR与目录清理；AC03对应生成器统计、报告、完整demo语句覆盖；AC04对应缺clang和O0/O2；AC05对应L/P/S与旧产物隔离；AC06对应静态资源；AC07对应请求/路径/Origin/并发/超时/输出限制及恢复；AC11对应逐阶段边界、算法调用次数、会话替换及错误停止。可将筛选词改为具体AC编号，未列出的筛选命令本轮未逐条执行。

## 浏览器复核

已验证环境：宿主Node26.13.0、本机Chrome159.0.8154.108、Playwright1.66.1。测试依赖只安装到忽略的out目录，不是网页运行依赖。首次安装可选工具：

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
npm install --prefix out/browser playwright --no-audit --no-fund
```

启动web服务后执行，已验证：

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
node scripts/check_web.cjs
```

脚本实际运行桌面1440×1120及手机390×844，检查四次点击的产物边界、运行中/完成/错误图标、会话延续、当前阶段ZIP、L/P/S停止、编辑重置与在途旧响应丢弃、O0/O2结果、精简生成页、报告和下载、键盘操作。断言无外部资源请求和控制台错误。证据 `evidence/step-browser.json` 与六张step前缀PNG；ZIP为 `out/browser/step-tokens.zip`、`step-ir.zip`。截图为AI目视，非用户独立验收。

ZIP独立校验，IR阶段10个文件，Token阶段5个文件；两个ZIP的 `testzip()` 均返回None：

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
python -X utf8 -c "import zipfile; z=zipfile.ZipFile('out/browser/step-ir.zip'); print(z.testzip()); print(len(z.namelist())); print(z.read('source.mc').decode('utf8'))"
```

## 原CLI与配置

已验证，stage13输出 `STAGE 13: PASS`，demo最后三行15、120、1，退出0：

```powershell
Set-Location -LiteralPath 'F:\codes\ai craps\minic-compiler'
docker compose config --quiet
docker compose run --rm -T compiler stage
'5' | docker compose run --rm -T compiler demo
```

## 数据与运行约束

源文件与规则只读；当前单人演示流程的产物保存在临时目录供下一阶段使用，开始新流程、重新生成分析器或退出服务时清理。保留产物需在页面导出ZIP；ZIP含源码、stdin、Token、AST、IR及本次可用的优化/汇编、执行信息，不包含机器程序二进制。CLI产物仍在宿主out目录。

网页用于本机课堂演示，默认127.0.0.1；Docker内部监听0.0.0.0但仅发布宿主127.0.0.1端口。请求最大96KiB，源码32KiB，stdin8KiB；编译20秒，执行3秒，子进程输出128KiB，单编译并发；容器512MiB/64进程。源程序通过真实机器码运行，本服务不是公网多租户执行平台。

大AST在SVG中可缩放/滚动，标识符显示超长部分省略，完整值在悬浮提示和导出文件中；超过1500节点引导导出。深层输入若触及现有序列化限制会返回复杂度错误。语言边界沿用README。
