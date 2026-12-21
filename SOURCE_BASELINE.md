# 来源与 GenAI 使用记录

## 已核实的基线

2026-12-21 本轮网页任务开始于 `main`，HEAD 为 `f108c92022ab0ae7cb5befbdd1dc79696759a407`。该版本已包含 `ccgen/`、`minic/` 编译核心、规则、77项测试、Docker配置和2026-12-20的正式报告。原README写明“基于已有实现整理为四人协作版本”。

当前材料未登记这个“已有实现”的原始来源、版本、许可证及可复用范围。须由团队按事实补充；Git提交记录和测试结果不能单独证明核心算法的原创性。本文件修复原README的失效链接，不将未确认来源写成自主原创。

## 本轮实际使用

- 工具：OpenAI Codex；网页文案采用 `humanizer-zh` 技能润色，页面设计参考 `frontend-design` 技能。
- 用途：新增网页HTML/CSS/JS、标准库编译API、Docker网页入口、交互与异常测试、文档复核与整理。网页代码与API由AI辅助编写，需团队按课程规定审核和理解后采用。
- 算法范围：本轮通过既有CLI调用生成器和编译器，未新增或重写Thompson、DFA、LR(1)、语义分析或LLVM IR翻译算法。
- 资料：查阅Python `http.server`、`subprocess` 官方文档；参考 [Compiler Explorer](https://github.com/compiler-explorer/compiler-explorer) 源码与编译产物并排的交互思路，已查看BSD-2-Clause许可，未复制其代码。浏览器测试使用Playwright；PDF读取使用pypdf，均仅为开发工具，不是业务运行依赖。

## 正式说明仍需团队填写

课程PDF第3页要求列出实际GenAI工具和主要用途，并要求核心算法由成员理解和自主实现。正式报告目前仅写“大语言模型编程助手”，还需成员核实并补齐此前实际使用的工具、原始实现来源、本人实现和修改的范围、算法手推与讲解记录。本轮事实不能追溯替代此前的开发经历。
