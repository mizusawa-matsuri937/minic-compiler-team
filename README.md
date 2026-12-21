# mini-C 编译器生成器与编译器

编译原理期末项目，基于已有实现整理为四人协作版本。生成器使用 Thompson、子集法、DFA 最小化和规范 LR(1)；编译器保存 Token、AST、LLVM IR，再调用 clang 生成机器程序。

## 网页演示

启动 Docker 的 Linux 引擎，在仓库根目录执行：

```powershell
docker compose up -d --build web
```

打开 [http://127.0.0.1:8080](http://127.0.0.1:8080)。点击「运行词法分析」，先看 Token，再点击继续，依次生成 AST、LLVM IR，最后编译运行。每次点击只执行一个阶段，流程图标随进度更新，已完成阶段可以回看，当前产物可以导出 ZIP。切换「分析器生成」可查看规则、生成分析器、下载 lexer.py / parser.py 或打开报告。

推荐先选「表达式」逐步查看产物，再选「完整演示」，输入 `5`，连续点击四次完成词法、语法、IR、编译运行，输出为 `15`、`120`、`1`。修改源码、输入或优化级别后从词法阶段重新开始。停止网页：`docker compose stop web`。有 Python 的环境也可运行 `python -B -m minic.web`；运行机器程序还需 clang 与链接环境。

详细说明见 [网页运行与复核](doc/task1/runbook.md)，界面见 [演示截图](doc/task1/evidence/step-ast.png)。

## 使用 Docker

宿主只需 Docker Desktop / Linux Docker Engine，无需宿主 Python、clang、pip 或 Graphviz。先启动 Docker 的 Linux 引擎，在仓库根目录执行：

```powershell
docker compose build
docker compose run --rm -T compiler test
'5' | docker compose run --rm -T compiler demo
```

最后三行是 `15`、`120`、`1`。第一次构建需要联网；命令行 compiler 容器禁用网络，web 服务向宿主回环地址发布端口。镜像包含 Python 3.13.7 和 clang-16，使用非 root 用户，源码只读挂载；命令行产物保存到宿主 `out/`，网页产物通过「导出结果」保存。普通源码变化不用重建镜像，Python 服务代码变化需重启 web。

Linux 宿主先创建输出目录并映射当前用户：

```bash
mkdir -p out
MINIC_UID=$(id -u) MINIC_GID=$(id -g) docker compose run --rm -T compiler test
printf '5\n' | MINIC_UID=$(id -u) MINIC_GID=$(id -g) docker compose run --rm -T compiler demo
```

Docker 生成的是 Linux 可执行文件，应在容器中运行。

## 查看产物和分阶段运行

- `out/frontend/report.html`：正规式、自动机状态数、FIRST、LR(1) 项目与 ACTION/GOTO、冲突报告。
- `out/demo/tokens.txt` / `tokens.json`：记号、属性、行列。
- `out/demo/ast.txt` / `ast.json` / `ast.html` / `ast.dot`：AST；HTML 自包含，可离线双击打开。
- `out/demo/demo.ll` / `demo.opt.ll` / `demo.s` / `demo`：IR、优化 IR、汇编、Linux 程序。

```powershell
docker compose run --rm -T compiler generate
docker compose run --rm -T compiler compile examples/demo.mc --stop-after ast
docker compose run --rm -T compiler compile examples/demo.mc --stop-after ir
'5' | docker compose run --rm -T compiler compile examples/demo.mc --run
```

源代码位于只读 `/workspace`，生成物写到 `/artifacts`。`compile` 使用 `generate` 生成的前端，`demo` 自动完成全流程。退出码 0 成功，1 源程序错误，2 用法/规则/路径错误，3 后端错误。默认 `docker compose run --rm -T compiler` 检查当前交付阶段。


## 正式文档与验证

- [程序设计文档（Word）](doc/Program_Design.docx)（历史旧版 PDF 已归档至 `doc/task2/source/Program_Design-20261220.pdf`）。
- [答辩演示文稿（PPT）](doc/minic-compiler-答辩PPT.pptx)（16 页，三人主体汇报 + 一人四步实机演示）。
- [历史验证摘要（2026-12-20）](doc/verification.json)；[本轮网页与完整回归记录](doc/task1/checklist.md)。
- [期末要求复核与待补材料](doc/task1/requirements-review.md)。
- [来源与 AI 使用说明](SOURCE_BASELINE.md)。



## 语言范围

仅支持课程 mini-C 文法与 // 注释；没有函数、数组、逻辑运算或一元负号。变量先声明后使用，整数为 i32，未初始化变量置零，加减乘按 32 位回绕。语法错误只报告第一个；不检查除零、INT_MIN/-1 或非法 read 输入等运行时错误。

生成器在写入前检查输入/输出重名、符号链接、硬链接及目录冲突，冲突退出 2 并保留输入。mini-C 驱动同样保护源程序和所选分析器。Python 标准库是业务代码的全部 Python 依赖；系统编译依赖由 Docker 隔离。
