# D 的分工与代码学习指南

D 负责 AST 可视化、统一 Docker 运行、集成验证和正式文档，提交 D1/D2/D3。重点是把可观察结果与算法及课程要求对应起来，不能只记录“运行成功”。

## D1：AST 可视化，等待 C1

代码：minic/astviz.py 的 children、label、text_tree、layout、html_tree、dot_tree、write。输入为 AST，输出文本树、DOT、自包含 HTML/SVG；不需要安装 Graphviz 或联网加载库。

children 遍历字典和列表中的 AST 子结点，label 排除内部字段与位置元数据。布局先计算子树占据宽度，再给父子结点定位；浏览器用实际文字包围盒重排，避免长标识符文字越框。页面提供适应宽度和原始大小，恢复原始大小时根结点应可见。

验证 stage 4 的小树，再手工检查一个很长的变量名和深层 BinaryOp。自动结构测试检查结点数和自包含，不等于人已经看过布局；正式验收必须记录实际浏览器、打开方式和操作结果。

## D2：容器运行入口，等待 C2

代码：scripts/container.py 的 main/execute；Dockerfile、compose.yaml 和 .dockerignore 的基础环境由 A 初始化，D 负责运行约定和后续调整。

镜像包含 Python 3.13.7 与 clang-16/系统链接库，源码 /workspace 只读，宿主 out 单独映射到 /artifacts。临时文件在容器 /tmp，不把本机 Python/clang 混进来。默认用户是 10001，运行禁用网络、丢弃 capabilities，不需要发布端口。

runner 提供 stage、test、generate、compile、demo。stage 检查当前增量；generate 生成前端，compile 使用已有前端，demo 连续生成、编译并运行；test 在容器临时目录运行测试。返回值必须传播给 Docker，不能出错仍返回 0。

验证 stage 8 查看 runner 帮助与配置。B3 前没有完整生成器，C3 前没有完整编译器；不能因为 CLI 显示了 demo 就认为早期阶段已经可运行。Dockerfile 改动需要重建，普通源码覆盖通过只读绑定即时生效。

## D3：集成、正式文档，等待 C3

代码：集成/独立入口/路径与 AST 回归测试，doc/Program_Design.docx、PDF 和 verification.json。此前各成员已经预置的模块测试也由 D 组织运行，但报告应区分代码归属与测试执行职责。

验证 stage 12，要求完整测试 0 failures/0 errors/0 skipped，再核对 demo。重点覆盖最长匹配、优先级、else 配对、错误定位、作用域、IR、两种优化级别输出一致、写入冲突保护、独立生成物和确定性。

正式报告应覆盖老师要求的整体方案、设计、实现、测试、团队协作、GenAI 使用。测试填写实际日期、环境、命令和输出。Contributors/Commit/Issues/PR 或替代材料只能取真实记录；14 个阶段计划不能伪装成已经发生的 14 次开发。

