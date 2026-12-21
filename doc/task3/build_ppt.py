from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EVID = ROOT / 'doc/task2/evidence'
ASSETS = HERE / 'assets'
OUT = ROOT / 'doc/minic-compiler-答辩PPT.pptx'

sys.path.insert(0, str(HERE))
from pptx_kit import Deck, FONT_MONO, FONT_SANS, Para, Run

TOTAL = 16


def chrome(slide, num, part, speaker, topic, steps=None, active=0, dark=False):
    rule = 'dark_rule' if dark else 'hairline'
    acc = 'accent_bright' if dark else 'accent'
    muted = 'muted'
    slide.text(0.65, 0.24, 5.4, 0.38, [
        Run(f'{part} · {speaker}', 11, FONT_MONO, acc, True, spc=20),
        Run(f'  /  {topic}', 11, FONT_SANS, muted),
    ], valign='ctr')
    if steps:
        runs = []
        for i, st in enumerate(steps):
            if i:
                runs.append(Run(' → ', 10, FONT_MONO, muted))
            if i == active:
                runs.append(Run(st, 10.5, FONT_SANS, acc, True))
            else:
                runs.append(Run(st, 10, FONT_SANS, 'paper' if (dark and i < active) else muted))
        slide.text(6.1, 0.24, 6.58, 0.38, runs, align='r', valign='ctr')
    slide.hline(0.65, 0.66, 12.03, rule, 0.7)
    slide.hline(0.65, 6.90, 12.03, rule, 0.7)
    slide.text(0.65, 6.96, 9.2, 0.32, Run('mini-C 编译器生成器与编译器 · 第四组（2026）', 10, FONT_SANS, muted), valign='ctr')
    slide.text(10.8, 6.96, 1.88, 0.32, [
        Run(f'{num:02d}', 10.5, FONT_MONO, 'white' if dark else 'ink', True),
        Run(f' / {TOTAL}', 10.5, FONT_MONO, muted),
    ], align='r', valign='ctr')


def header(slide, title, lead, dark=False):
    slide.text(0.65, 0.76, 12.03, 0.58, Run(title, 24, FONT_SANS, 'white' if dark else 'ink', True), valign='ctr')
    slide.text(0.65, 1.36, 12.03, 0.44, Run(lead, 14.5, FONT_SANS, 'paper' if dark else 'body'), valign='ctr')
    slide.hline(0.65, 1.86, 12.03, 'dark_rule' if dark else 'hairline', 0.6)


def handoff(slide, text):
    slide.rect(0.65, 6.02, 12.03, 0.68, fill='tint')
    slide.rect(0.65, 6.02, 0.08, 0.68, fill='accent')
    slide.text(0.92, 6.02, 11.6, 0.68, Run(text, 14.5, FONT_SANS, 'accent', True), valign='ctr')


def build():
    deck = Deck('mini-C 编译器生成器与编译器 · 答辩汇报', '第四组')

    # P01 封面
    s = deck.slide('ink')
    s.rect(0.65, 0.55, 0.9, 0.06, fill='accent_bright')
    s.text(0.65, 0.72, 6.8, 0.38, Run('编译原理期末项目答辩 · 第四组（2026）', 13.5, FONT_SANS, 'accent_bright', True))
    s.text(7.8, 0.72, 4.88, 0.38, Run('讲解 7 分钟 + 演示 3 分钟 · 问答 5 分钟', 12.5, FONT_SANS, 'muted'), align='r')

    s.text(0.65, 1.32, 7.8, 1.72, Run('mini-C 编译器\n生成器与编译器', 38, FONT_SANS, 'white', True), line_spacing=1.18)
    s.text(0.65, 3.06, 7.6, 0.96, Run('输入词法和语法规则，自动造出分析器，再把 mini-C 代码一步步变成能跑的可执行程序。', 16.5, FONT_SANS, 'paper'), line_spacing=1.36)

    s.vline(8.72, 1.35, 2.75, 'dark_rule', 1.0)
    kpis = [
        ('37 条', '课程附录文法原样支持', False),
        ('91 项', '自动化回归全部通过', True),
        ('4 步', '网页点击逐步演示编译', False),
    ]
    for i, (val, lbl, hl) in enumerate(kpis):
        yy = 1.35 + i * 0.94
        if i:
            s.hline(9.0, yy - 0.12, 3.68, 'dark_rule', 0.6)
        s.text(9.0, yy, 1.35, 0.68, Run(val, 24, FONT_MONO, 'accent_bright' if hl else 'white', True), valign='ctr')
        s.text(10.42, yy, 2.26, 0.68, Run(lbl, 14, FONT_SANS, 'paper'), valign='ctr')

    s.hline(0.65, 4.42, 12.03, 'dark_rule', 0.8)
    parts = [
        ('Part 1', '周禹佟 · P01–05', '整体思路与词法生成', '两层结构、演示例子、自动机切词与容错'),
        ('Part 2', '徐亦尘 · P06–09', '语法生成与语法树', '规范 LR(1)、else 配对、建树与通用性'),
        ('Part 3', '刘夏 · P10–14', '语义、IR、测试与协作', '作用域检查、LLVM IR、测试与 PR 证据'),
        ('现场演示', '付林轩 · P15–16', '网页四步实机演示', '规则生成、demo 四步运行与实时报错'),
    ]
    for i, (tag, who, ttl, desc) in enumerate(parts):
        xx = 0.65 + i * 3.06
        s.text(xx, 4.64, 2.85, 0.36, [
            Run(tag + '  ', 13.5, FONT_MONO, 'accent_bright', True),
            Run(who, 12, FONT_SANS, 'muted'),
        ])
        s.text(xx, 5.04, 2.85, 0.44, Run(ttl, 16, FONT_SANS, 'white', True))
        s.text(xx, 5.54, 2.85, 0.98, Run(desc, 13.5, FONT_SANS, 'paper'), line_spacing=1.35)

    s.hline(0.65, 6.90, 12.03, 'dark_rule', 0.7)
    s.text(0.65, 6.96, 9.5, 0.32, Run('仓库地址：https://github.com/revival-of-hope/minic-compiler', 10.5, FONT_MONO, 'muted'), valign='ctr')
    s.text(10.8, 6.96, 1.88, 0.32, [Run('01', 10.5, FONT_MONO, 'white', True), Run(f' / {TOTAL}', 10.5, FONT_MONO, 'muted')], align='r', valign='ctr')
    s.set_notes('各位老师同学大家好，我们是第四组。今天汇报我们的编译原理期末项目 mini-C 编译器生成器与编译器。简单说，我们做了一套读入规则就能自动造出分析器的工具，再用它把 mini-C 源码一步步编译成可执行程序。整场 10 分钟分四段：我先讲整体思路和词法生成，徐亦尘讲语法生成和语法树，刘夏讲语义、LLVM IR、测试和团队协作，最后付林轩带大家用 3 分钟现场操作网页实验台。')

    p1_steps = ['整体思路', '演示例子', '词法生成', '词法容错']

    # P02 两层架构
    s = deck.slide()
    chrome(s, 2, 'Part 1', '周禹佟', '整体思路与词法生成', p1_steps, 0)
    header(s, '先造工具，再用工具：把生成器和编译器拆成两层', '课程要求输入语言规则就能产出分析器，所以我们不把 mini-C 写死在程序里。')
    s.image(ASSETS / 'fig_arch.png', 0.65, 2.02, 7.65, 4.66, align_h='l', align_v='ctr', border='hairline')

    pts2 = [
        ('不写死具体语言', '生成器只读规则文本，里面没有一条针对 mini-C 的特判代码，换一套规则就能造别的语言。'),
        ('分析器可独立运行', '产出的 lexer.py 和 parser.py 只用 Python 标准库，脱离整个项目文件夹也能单独跑。'),
        ('每一步产物都看得见', '切出来的词、语法树、中间代码和程序输出都会保存，方便排错，答辩时也能逐步对照。'),
    ]
    for i, (t, b) in enumerate(pts2):
        yy = 2.10 + i * 1.54
        if i:
            s.hline(8.58, yy - 0.14, 4.10, 'hairline', 0.6)
        s.text(8.58, yy, 4.10, 0.40, Run(f'0{i+1}  {t}', 16.5, FONT_SANS, 'accent', True))
        s.text(8.58, yy + 0.44, 4.10, 0.96, Run(b, 14, FONT_SANS, 'body'), line_spacing=1.32)
    s.set_notes('为什么不直接手写一个 mini-C 编译器，而要拆成两层？因为作业考的是编译器生成器。看左图：第一层是通用生成器 ccgen，读入词法和语法规则，算出自动机和 LR(1) 表，输出独立的 lexer.py 和 parser.py；第二层是编译器 minic，加载这两个文件，把源码一步步变成 Token、AST、LLVM IR 和可执行程序。这样拆开，换套规则就能支持别的语言，每一步的结果也都能直接看到。')

    # P03 演示例子
    s = deck.slide()
    chrome(s, 3, 'Part 1', '周禹佟', '整体思路与词法生成', p1_steps, 1)
    header(s, '后面几页都跟着这两段真实代码走一遍', '一段 18 行程序覆盖作业全部五类语句，另配两行算术样例方便看清语法树和 IR。')
    s.rect(0.65, 2.02, 6.95, 4.68, fill='tint')
    s.rect(0.65, 2.02, 0.08, 4.68, fill='accent')
    s.text(0.92, 2.10, 6.5, 0.36, Run('完整演示程序 · examples/demo.mc', 14, FONT_SANS, 'accent', True))
    demo_lines = [
        ('int n; int i = 1;', '变量声明'),
        ('int sum = 0; int fact = 1;', '初值初始化'),
        ('read(n);', '输入语句'),
        ('while (i <= n) {', 'while 循环'),
        ('    sum = sum + i;', '赋值与加法'),
        ('    fact = fact * i;', '赋值与乘法'),
        ('    i = i + 1;', ''),
        ('}', ''),
        ('write(sum);', '输出累加和'),
        ('write(fact);', '输出阶乘'),
        ('if (n - n / 2 * 2 == 0) {', 'if-else 分支'),
        ('    write(0);', '偶数输出 0'),
        ('} else {', ''),
        ('    write(1);', '奇数输出 1'),
        ('}', ''),
    ]
    paras = []
    for code_ln, tag in demo_lines:
        rs = [Run(code_ln.ljust(34), 12.6, FONT_MONO, 'ink')]
        if tag:
            rs.append(Run(tag, 12.2, FONT_SANS, 'accent'))
        paras.append(Para(rs, line_spacing=1.18))
    s.text(0.92, 2.48, 6.55, 4.24, paras)

    s.rect(7.92, 2.02, 4.76, 2.06, fill='white', line='hairline', line_pt=0.9)
    s.text(8.16, 2.14, 4.3, 0.38, Run('demo.mc 运行目标（输入 5）', 15.5, FONT_SANS, 'accent', True))
    s.text(8.16, 2.58, 4.3, 1.38, [
        Para([Run('15   ', 18, FONT_MONO, 'ink', True), Run('1 + 2 + 3 + 4 + 5 累加和', 14, FONT_SANS, 'body')], space_after=4),
        Para([Run('120  ', 18, FONT_MONO, 'ink', True), Run('5! 阶乘结果', 14, FONT_SANS, 'body')], space_after=4),
        Para([Run('1    ', 18, FONT_MONO, 'accent', True), Run('5 为奇数（偶数则输出 0）', 14, FONT_SANS, 'body')]),
    ])

    s.rect(7.92, 4.28, 4.76, 1.56, fill='tint')
    s.text(8.16, 4.40, 4.3, 0.38, Run('两行细节样例（用来看清每步结构）', 14.5, FONT_SANS, 'ink', True))
    s.text(8.16, 4.84, 4.3, 0.92, Run('int x = 1 + 2 * 3;\nwrite(x);', 15, FONT_MONO, 'accent', True), line_spacing=1.35)

    s.text(7.92, 6.04, 4.76, 0.66, Run('源码拿到手只是一串文字，第一关先把它切成一个个“词”。', 14.2, FONT_SANS, 'body', True), valign='ctr')
    s.set_notes('为了让后面每一步都有具体参照，我们准备了两段代码。左边是 18 行的 demo.mc，把作业要求的声明、赋值、输入输出、循环和条件分支全放在一起，输入 5 会依次输出 15、120 和 1。右边下面还有一段两行的小例子 int x = 1 + 2 * 3; write(x);，后面专门拿它看语法树和中间代码。下面先看第一关：怎么把文本切成一个个词。')

    # P04 词法生成
    s = deck.slide()
    chrome(s, 4, 'Part 1', '周禹佟', '整体思路与词法生成', p1_steps, 2)
    header(s, '词法生成：把 27 条词法规则一步步压成 44 个状态', '不借用 Python 内置 re，自己按课本顺序走完正规式 → NFA → DFA → 最小 DFA。')

    stats4 = [
        ('① Thompson 算法', '177', 'NFA 状态', '27 条规则合并建图', False),
        ('② 子集法', '48', 'DFA 状态', '消除不确定跳转', False),
        ('③ 等价状态划分', '44', '最小 DFA', '合并等价状态，压掉 75%', True),
    ]
    for i, (st, num, unit, note, hl) in enumerate(stats4):
        xx = 0.65 + i * 4.14
        s.rect(xx, 2.00, 3.74, 1.18, fill='tint' if hl else 'white', line='accent' if hl else 'hairline', line_pt=1.2 if hl else 0.8)
        s.text(xx + 0.18, 2.08, 3.38, 0.34, Run(st, 13, FONT_SANS, 'accent' if hl else 'muted', True))
        s.text(xx + 0.18, 2.42, 1.18, 0.64, Run(num, 28, FONT_MONO, 'accent' if hl else 'ink', True), valign='ctr')
        s.text(xx + 1.38, 2.42, 2.22, 0.34, Run(unit, 14, FONT_SANS, 'ink', True))
        s.text(xx + 1.38, 2.76, 2.22, 0.34, Run(note, 12.2, FONT_SANS, 'body'))
        if i < 2:
            s.text(xx + 3.74, 2.34, 0.40, 0.50, Run('→', 20, FONT_MONO, 'accent', True), align='ctr', valign='ctr')

    s.image(EVID / 'result-tokens.png', 0.65, 3.36, 4.10, 3.36, align_h='l', align_v='ctr', border='hairline')
    s.text(4.95, 3.38, 7.73, 0.40, Run('扫描器怎么切词？靠三条简单规则', 17, FONT_SANS, 'ink', True))
    rules4 = [
        ('谁长听谁（最长匹配）', '读到 <= 不拆成 < 和 =；读到 integer 整词认成变量名，不切出 int。'),
        ('一样长按规则顺序', '关键字写在变量名前，所以 int 归关键字，x 归变量名并保留原文。'),
        ('空白和注释直接跳过', '空格、换行和 // 单行注释（支持中文）自动忽略，只送有效记号。'),
    ]
    for i, (t, b) in enumerate(rules4):
        yy = 3.88 + i * 0.96
        s.text(4.95, yy, 7.73, 0.36, Run(f'• {t}', 15, FONT_SANS, 'accent', True))
        s.text(5.16, yy + 0.36, 7.52, 0.58, Run(b, 13.8, FONT_SANS, 'body'), line_spacing=1.24)
    s.set_notes('词法生成器完全没有调 Python 的 re 模块，而是按课本三步算法自己写完：先把 27 条词法规则做成 177 个状态的 NFA，再用子集法去掉不确定性得到 48 个状态的 DFA，最后按等价状态划分压成 44 个状态的最小 DFA。左下是网页跑完两行例子的真实 Token 表，每个词的种别码、属性和行列号都很清楚。切词记住两句话：谁长听谁，所以 <= 不会被拆开；一样长按规则顺序，所以 int 是关键字而 integer 是变量名。')

    # P05 词法容错 + 交棒
    s = deck.slide()
    chrome(s, 5, 'Part 1', '周禹佟', '整体思路与词法生成', p1_steps, 3)
    header(s, '遇到不认识的字符不崩溃，一次把错全报出来', '扫描器遇到非法字符不会停在第一处，而是记下位置、跳过它继续把整份文件扫完。')

    s.rect(0.65, 2.06, 6.05, 1.56, fill='white', line='hairline', line_pt=0.9)
    s.text(0.88, 2.16, 5.6, 0.38, Run('含非法字符反例 · lex_error.mc', 14, FONT_SANS, 'accent', True))
    s.text(0.88, 2.58, 5.6, 0.96, Run('1  int a = 3 @ 4;\n2  a = a $ 2;', 15.5, FONT_MONO, 'ink'), line_spacing=1.45)

    s.rect(0.65, 3.84, 6.05, 1.90, fill='ink')
    s.text(0.88, 3.96, 5.6, 0.38, Run('实际错误输出（一次报全 · 退出码 1）', 13.5, FONT_SANS, 'accent_bright', True))
    s.text(0.88, 4.42, 5.6, 1.20, Run("lex_error.mc:1:11: 词法错误[L001]: 非法字符 '@'\nlex_error.mc:2:7:  词法错误[L001]: 非法字符 '$'", 13.5, FONT_MONO, 'white'), line_spacing=1.48)

    steps5 = [
        ('01  准确定位', '在自动机起点找不到合法转移时，立刻记下精确的行号和列号。'),
        ('02  跳过续扫', '跳过当前坏字符继续往后扫描，不需要改一个错就重跑一次。'),
        ('03  及时拦停', '扫描结束后发现存在词法错，直接停止，不把残缺记号交给语法分析。'),
    ]
    for i, (t, b) in enumerate(steps5):
        yy = 2.08 + i * 1.24
        if i:
            s.hline(7.08, yy - 0.12, 5.60, 'hairline', 0.6)
        s.text(7.08, yy, 5.60, 0.38, Run(t, 16, FONT_SANS, 'accent', True))
        s.text(7.08, yy + 0.40, 5.60, 0.72, Run(b, 14.2, FONT_SANS, 'body'), line_spacing=1.28)

    handoff(s, '接下来交给 Part 2（徐亦尘）：一串扁平的词已经切好了，怎么把它们拼成有层级的语法树？')
    s.set_notes('如果源代码里写错了字符怎么办？看左边这个反例，第一行混了 @，第二行混了 $。我们的词法器不会崩溃，也不会报完第一处就退出，而是跳过当前字符继续扫，一次把两处错误和准确行列号全都列出来，然后直接停在这里，不往语法阶段送脏数据。好，词已经切好了，但现在它们还只是排成一排的单词，程序还不知道先算乘还是先算加。下面交给徐亦尘，讲语法分析器怎么把这串词建成一棵树。')

    p2_steps = ['方法选型', '处理歧义', '建语法树', '通用验证']

    # P06 Part 2 章节页 + LR(1) 选型
    s = deck.slide('ink')
    chrome(s, 6, 'Part 2', '徐亦尘', '语法生成与语法树', p2_steps, 0, dark=True)
    header(s, '语法生成：为什么选用规范 LR(1)？', '课程附录给了 37 条文法规则，我们需要一种既不用改写规则、报错又准确的方法。', dark=True)

    s.table(
        0.65, 2.08,
        [2.05, 3.15, 2.75],
        [0.64, 1.05, 1.05, 1.24],
        [
            ['候选方法', '能不能直接用 37 条规则', '语法报错表现'],
            ['LL(1)', '不行，必须手动改写消除左递归', '改写容易打乱算术左结合'],
            ['SLR / LALR(1)', '可以，合并后约 76 个状态', '出错前可能多归约一步，提示偏宽'],
            ['规范 LR(1)\n（本项目采用）', '37 条规则原样保留\n加增广共 38 条，生成 264 个状态', '出错当场精准列出期望符号'],
        ],
        header_fill='dark_card', rule_strong='accent_bright', rule_thin='dark_rule',
        body_size=14, header_size=14.2, accent_row=3, dark=True,
    )

    s.rect(8.92, 2.08, 3.76, 4.50, fill='dark_card', line='dark_rule', line_pt=0.9)
    s.text(9.18, 2.24, 3.24, 0.42, Run('分析表怎么算出来的？', 16.5, FONT_SANS, 'accent_bright', True))
    lr_steps = [
        ('1. 算 FIRST 集', '求出每个语法成分可能以哪些词开头，以及能不能推导为空串。'),
        ('2. 展开 LR(1) 状态', '带着向前看符号求闭包，不强行合并状态，得到 264 个状态。'),
        ('3. 填 ACTION / GOTO', '读到终结符查移进还是归约，归约完查下一步跳到哪个状态。'),
    ]
    for i, (t, b) in enumerate(lr_steps):
        yy = 2.82 + i * 1.22
        s.text(9.18, yy, 3.24, 0.36, Run(t, 14.8, FONT_SANS, 'white', True))
        s.text(9.18, yy + 0.38, 3.24, 0.78, Run(b, 13.5, FONT_SANS, 'paper'), line_spacing=1.26)
    s.set_notes('谢谢周禹佟。拿到单词列表后，第二步是语法分析。课程附录给了 37 条上下文无关文法，为什么我们选规范 LR(1)？看左表对比：LL(1) 不能直接处理左递归，改写文法不仅麻烦，还容易把加减乘除的左结合搞乱；LALR(1) 虽然状态少，但报错前可能多归约一步，提示不够准。用规范 LR(1) 可以把 37 条文法一字不改原样保留，算出 264 个状态只要一瞬间，而且出错瞬间就能报出最准的期望符号。')

    # P07 悬空 else 与冲突处理
    s = deck.slide()
    chrome(s, 7, 'Part 2', '徐亦尘', '语法生成与语法树', p2_steps, 1)
    header(s, '遇到语法歧义不乱猜：只放行 else 就近配对，其余报错', '嵌套 if-else 天然有两种理解方式，我们在规则里明确约定，未声明的歧义一律拒绝。')

    s.rect(0.65, 2.04, 6.02, 4.64, fill='white', line='hairline', line_pt=0.9)
    s.rect(0.65, 2.04, 6.02, 0.08, fill='accent')
    s.text(0.92, 2.26, 5.48, 0.40, Run('放行已知歧义：悬空 else（整张表仅 2 处）', 16.5, FONT_SANS, 'accent', True))
    s.rect(0.92, 2.76, 5.48, 0.62, fill='tint')
    s.text(1.08, 2.76, 5.20, 0.62, Run('if (a) if (b) x = 1; else x = 2;', 14.5, FONT_MONO, 'ink', True), valign='ctr')
    s.text(0.92, 3.54, 5.48, 0.96, Run('规则文件写明 %prefer shift else：看到 else 时优先继续读入（移进），让它自然配给里面最近的 if (b)。', 14.2, FONT_SANS, 'body'), line_spacing=1.32)
    s.table(
        0.92, 4.66, [1.25, 1.35, 2.88], [0.50, 0.56, 0.56],
        [
            ['冲突状态', '向前看符号', '最终决定（记录在报告）'],
            ['状态 251', 'else', '选择移进（配给最近 if）'],
            ['状态 256', 'else', '选择移进（配给最近 if）'],
        ],
        body_size=13.5, header_size=13.5,
    )

    s.rect(6.96, 2.04, 5.72, 4.64, fill='tint')
    s.rect(6.96, 2.04, 5.72, 0.08, fill='ink')
    s.text(7.24, 2.26, 5.18, 0.40, Run('拒绝未知歧义：直接中止，不写半成品', 16.5, FONT_SANS, 'ink', True))
    s.text(7.24, 2.82, 5.18, 0.72, Run('Exit 2 · 磁盘零写入', 26, FONT_MONO, 'accent', True), valign='ctr')
    rej = [
        '只要删掉 %prefer shift else，生成器立刻报出 else 冲突并退出。',
        '如果输入 E -> E + E 这种二义规则，立刻打印所在状态和冲突项目并拒写。',
        '所有表项和冲突检查都在内存完成，绝不替规则作者悄悄猜测。',
    ]
    for i, line in enumerate(rej):
        s.text(7.24, 3.74 + i * 0.90, 5.18, 0.80, Run(f'• {line}', 14.2, FONT_SANS, 'body'), line_spacing=1.30)
    s.set_notes('不过写过 C 语言都知道，嵌套 if-else 存在经典的悬空 else 歧义。看左边这一行：else 到底跟外面的 if (a) 配还是跟里面的 if (b) 配？我们在规则文件明确写了一句 %prefer shift else，让分析器在看到 else 时优先移进，自然配给最近的 if (b)。整张 264 状态的表里只有 251 和 256 这两处冲突。右边是我们的安全底线：除了明确声明的规则，任何其他歧义比如 E -> E + E，生成器都会直接打印冲突原因并退出，绝不悄悄乱猜。')

    # P08 边归约边建树 + 真实 AST 图
    s = deck.slide()
    chrome(s, 8, 'Part 2', '徐亦尘', '语法生成与语法树', p2_steps, 2)
    header(s, '边归约边建树：从 1 + 2 * 3 看清运算符优先级', '文法按“关系 → 加减 → 乘除 → 因子”分层，归约时同步拼出正确层级的抽象语法树。')

    steps8 = [
        ('① 先读入 1 + 2', '状态栈和值栈同步压入 1、+、2，此时还不急着合并加法。'),
        ('② 向前看到乘号 *', '查表知乘法更紧，拒绝归约 +，把 * 和 3 压进栈。'),
        ('③ 先合成 2 * 3 子树', '归约 Term * Factor，同步建出乘法节点 BinaryOp(*)。'),
        ('④ 再合成顶层加法', '归约 AddExpr + Term，长出上层加法节点 BinaryOp(+)。'),
    ]
    for i, (t, b) in enumerate(steps8):
        yy = 2.04 + i * 1.00
        s.text(0.65, yy, 5.80, 0.38, Run(t, 15.8, FONT_SANS, 'accent' if i == 1 else 'ink', True))
        s.text(0.65, yy + 0.38, 5.80, 0.56, Run(b, 14, FONT_SANS, 'body'), line_spacing=1.22)

    s.rect(0.65, 6.14, 5.80, 0.54, fill='tint')
    s.rect(0.65, 6.14, 0.08, 0.54, fill='accent')
    s.text(0.86, 6.14, 5.52, 0.54, Run('分层文法同样保证 8/4/2 左结合，并精准拦下 a<b<c。', 13.5, FONT_SANS, 'accent', True), valign='ctr')

    s.image(EVID / 'result-ast.png', 6.72, 2.02, 5.96, 4.68, align_h='ctr', align_v='ctr', border='hairline')
    s.set_notes('分析表建好后，运行时到底是怎么长出一棵树的？我们拿两行小例子里的 1 + 2 * 3 走一遍。读到 1 + 2 时，分析器往前瞄了一眼看到乘号，查表知道乘法更紧，所以不合并 1 + 2，而是继续把乘号和 3 压栈；先归约出 2 * 3 这棵乘法子树，最后才归约外面的加法。大家直接看右边网页画出来的真实抽象语法树：+ 在上面，2 * 3 挂在右边，层次一清二楚。如果遇到作业禁止的连续比较 a < b < c，也会在第二个小于号当场精准报错。')

    # P09 通用性验证 + 交棒 Part 3
    s = deck.slide()
    chrome(s, 9, 'Part 2', '徐亦尘', '语法生成与语法树', p2_steps, 3)
    header(s, '不只是 mini-C：换一套规则文件，生成器照样工作', '规则与代码彻底分开，换上四则计算器规则就能直接造出另一套独立前端。')

    s.image(EVID / 'web-generator.png', 0.65, 2.04, 6.85, 3.80, align_h='l', align_v='ctr', border='hairline')

    pts9 = [
        ('换规则零改码', '用四则计算器规则（calc.lex / calc.grammar）零改码即可生成完整计算器前端。'),
        ('生成物脱离仓库可用', '下载的 lexer.py 和 parser.py 不导入原项目，拷到别处用 Python 标准库就能跑。'),
        ('附带离线构造报告', '每次生成同步输出 report.html，把状态数、FIRST 集、分析表和冲突全部公开。'),
    ]
    for i, (t, b) in enumerate(pts9):
        yy = 2.04 + i * 1.28
        if i:
            s.hline(7.80, yy - 0.10, 4.88, 'hairline', 0.6)
        s.text(7.80, yy, 4.88, 0.38, Run(f'0{i+1}  {t}', 15.8, FONT_SANS, 'accent', True))
        s.text(7.80, yy + 0.38, 4.88, 0.78, Run(b, 14, FONT_SANS, 'body'), line_spacing=1.26)

    handoff(s, '接下来交给 Part 3（刘夏）：语法树已经建好了，怎么检查变量逻辑、转成 LLVM IR 并真正跑起来？')
    s.set_notes('最后怎么证明我们的生成器不是只为 mini-C 定制的？我们在测试里换了一套四则计算器的词法和语法规则，生成器代码一行不改，直接造出了能跑的计算器前端。左边是网页里的分析器生成界面，可以切换看规则、点一下重新生成、打开完整构造报告，也能直接把独立的 lexer.py 和 parser.py 下载下来。好，前端分析器到这里就讲完了，下面交给刘夏，讲拿到语法树之后怎么查语义、生成 LLVM IR，以及我们的测试和协作过程。')

    p3_steps = ['语义检查', 'IR 与后端', '容器与测试', '团队协作', 'GenAI 说明']

    # P10 Part 3 章节页 + 语义检查
    s = deck.slide('ink')
    chrome(s, 10, 'Part 3', '刘夏', '语义、IR、测试与协作', p3_steps, 0, dark=True)
    header(s, '语义检查：语法对了还不够，还得查变量合不合理', '生成中间代码前先沿语法树检查变量作用域和数值上限，把三类逻辑错一次找齐。', dark=True)

    s.rect(0.65, 2.06, 6.62, 4.58, fill='dark_card', line='dark_rule', line_pt=0.9)
    s.text(0.92, 2.20, 6.10, 0.38, Run('反例源码 · semantic_error.mc', 14.5, FONT_SANS, 'accent_bright', True))
    sem_lines = [
        ('1  int a = 1;', '正常，分配 %a.addr', False),
        ('2  int a = 2;', '错 [S002] 同层重复声明', True),
        ('3  b = a + 1;', '错 [S001] 变量 b 未声明', True),
        ('4  int c = 2147483648;', '错 [S003] 超 32 位上限', True),
        ('5  { int a = 3; }', '正常，内层 %a.addr.1', False),
        ('6  read(d);', '错 [S001] 变量 d 未声明', True),
    ]
    s_paras = []
    for ln, note, err in sem_lines:
        s_paras.append(Para([
            Run(ln.ljust(25), 13.5, FONT_MONO, 'white'),
            Run(note, 13.5, FONT_SANS, 'accent_bright' if not err else 'paper', err),
        ], line_spacing=1.42))
    s.text(0.92, 2.66, 6.12, 3.10, s_paras)
    s.hline(0.92, 5.86, 6.08, 'dark_rule', 0.6)
    s.text(0.92, 5.96, 6.08, 0.54, Run('结果：按行列顺序一次报全 4 处错误，阻断后续 IR 生成。', 14, FONT_SANS, 'accent_bright', True), valign='ctr')

    s.text(7.62, 2.12, 5.06, 0.42, Run('怎么管嵌套代码块里的同名变量？', 17, FONT_SANS, 'accent_bright', True))
    s.text(7.62, 2.60, 5.06, 1.48, Run('用作用域栈管理变量表：每次进入 { ... } 代码块或分支循环体就压入一层新表，离开时弹出。查找变量由内向外找，重复声明只查当前层。', 14.5, FONT_SANS, 'paper'), line_spacing=1.35)

    s.hline(7.62, 4.24, 5.06, 'dark_rule', 0.7)
    s.text(7.62, 4.44, 5.06, 0.42, Run('给不同层同名变量发独立地址', 17, FONT_SANS, 'accent_bright', True))
    s.text(7.62, 4.92, 5.06, 1.54, Run('像第 5 行内层重新声明 int a 是合法遮蔽，语义检查会给它分配独立存储名 %a.addr.1，外层仍是 %a.addr，翻译成 IR 时绝不串门。', 14.5, FONT_SANS, 'paper'), line_spacing=1.35)
    s.set_notes('谢谢徐亦尘，接下来由我汇报后半段。语法树合法不代表程序没逻辑错，比如用了没定义的变量、同一个块里重复声明，或者整数超过 32 位上限。看左边这段反例，语义检查会把这三类错按行列排好序一次全部报出来，并且阻止继续生成 IR。特别注意第 5 行，大括号里再写一个 int a 是合法的，我们的作用域栈会给它单独分配 %a.addr.1，不会覆盖外层的 %a.addr。')

    # P11 LLVM IR + clang 后端
    s = deck.slide()
    chrome(s, 11, 'Part 3', '刘夏', '语义、IR、测试与协作', p3_steps, 1)
    header(s, '把语法树翻译成 LLVM IR，再交给 clang 变成可执行程序', '纯 Python 直接生成标准文本 IR，不引入第三方库，再由 clang 完成优化、汇编与链接。')

    s.image(EVID / 'result-ir.png', 0.65, 2.02, 5.05, 4.68, align_h='l', align_v='ctr', border='hairline')

    pts11 = [
        ('表达式与变量怎么翻', '变量空间集中在函数开头分配（alloca）；像左图 1+2*3，先算 mul 存进 %t1，再算 add 存进 %t2，写入变量 x。'),
        ('分支、循环与输入输出', 'if 拆成 then/else/end 按条件跳转，while 拆成 cond/body/end 循环跳回；read 和 write 直接调用 scanf / printf。'),
        ('接入 clang 优化并运行', '把生成的 .ll 交给 clang 一键优化、汇编并链接出可执行程序。实测 -O0 和 -O2 跑 demo.mc 输出完全一致。'),
    ]
    for i, (t, b) in enumerate(pts11):
        yy = 2.08 + i * 1.54
        if i:
            s.hline(5.96, yy - 0.16, 6.72, 'hairline', 0.6)
        s.text(5.96, yy, 6.72, 0.40, Run(f'0{i+1}  {t}', 16.5, FONT_SANS, 'accent', True))
        s.text(5.96, yy + 0.42, 6.72, 0.94, Run(b, 14.2, FONT_SANS, 'body'), line_spacing=1.30)
    s.set_notes('语义检查通过后，就沿着语法树直接输出文本格式的 LLVM IR。左边是两行例子生成的真实 IR：开头用 alloca 给变量 x 开好空间，接着先做 mul 算 2 乘 3，再做 add 加 1，存进 x，最后读取出来交给 printf 打印。遇到 if 和 while 时，拆成几个基本块互相跳转。拿到 .ll 之后，后端调用现成的 clang 完成优化、汇编和链接，直接得到能跑的机器程序。')

    # P12 Docker 与 91 项全绿测试
    s = deck.slide()
    chrome(s, 12, 'Part 3', '刘夏', '语义、IR、测试与协作', p3_steps, 2)
    header(s, '换台电脑也能直接跑：Docker 统一环境与 91 项全绿测试', '用容器隔离 Python 和 clang 版本差异，靠全量自动化回归守住每个编译阶段。')

    k12 = [
        ('91 项', '自动化测试全绿', '0 失败 · 0 错误 · 0 跳过\n原有 77 项核心 + 14 项网页', True),
        ('37 / 37', '课程文法全对齐', '与课程附录逐条核对零差异', False),
        ('Docker', '开箱即用环境', 'Python 3.13.7 + clang 16\n非 root 运行，源码只读挂载', False),
    ]
    for i, (num, ttl, sub, hl) in enumerate(k12):
        yy = 2.04 + i * 1.56
        s.rect(0.65, yy, 3.85, 1.38, fill='tint' if hl else 'white', line='accent' if hl else 'hairline', line_pt=1.2 if hl else 0.8)
        s.text(0.86, yy + 0.12, 1.65, 0.56, Run(num, 24, FONT_MONO, 'accent' if hl else 'ink', True), valign='ctr')
        s.text(2.45, yy + 0.20, 1.90, 0.40, Run(ttl, 14.5, FONT_SANS, 'ink', True), valign='ctr')
        s.text(0.86, yy + 0.70, 3.45, 0.62, Run(sub, 13, FONT_SANS, 'body'), line_spacing=1.24)

    s.table(
        4.82, 2.04, [1.85, 4.75, 1.26], [0.58, 0.96, 0.96, 0.96, 1.06],
        [
            ['测试范围', '核心验证场景', '结果'],
            ['自动机与词法', '(a|b)*abb 等价性、最长匹配、中文注释、非法字符一次报全', '通过'],
            ['文法与语法树', '先乘后加、左结合、悬空 else、禁止 a<b<c、计算器规则通用性', '通过'],
            ['语义与编译运行', '作用域遮蔽、错误阻断、demo 输入 5 在 -O0/-O2 均输出 15/120/1', '通过'],
            ['网页逐步边界', '点一次只跑一阶段、前三次不调 clang、导出 ZIP 隔离、编辑重置', '通过'],
        ],
        body_size=13.8, header_size=14,
    )
    s.set_notes('光跑通一个例子还不够，我们用 Docker 把 Python 3.13 和 clang 16 打进统一镜像，换谁的电脑拉下来就能直接测。在容器里跑完了全部 91 项自动化测试，包括原来核心编译链的 77 项和网页实验台的 14 项，0 失败 0 跳过。右边列出了测试覆盖的四块重点，特别是网页端专门断言了前三次点击绝不提前调用 clang，保证每一步都是真正在分阶段执行。')

    # P13 团队协作与 B3/C3/D3
    s = deck.slide()
    chrome(s, 13, 'Part 3', '刘夏', '语义、IR、测试与协作', p3_steps, 3)
    header(s, '四人三轮交替推进：GitHub 真实提交与 B3、C3、D3 里程碑', '用 doc/team 协作顺序表管好分工与接口，按 Fork + PR 把四人代码一步步合并到主线。')

    s.image(EVID / 'contributors.png', 0.65, 2.02, 5.55, 4.68, align_h='l', align_v='ctr', border='hairline')

    s.table(
        6.48, 2.02, [1.38, 1.18, 3.64], [0.50, 0.80, 0.80, 0.80],
        [
            ['关键 PR', '负责人', '里程碑交付与合并证据'],
            ['B3 · #7', '徐亦尘', '独立 parser、完整生成器与报告；组长 Approved 合并'],
            ['C3 · #8', '刘夏', '13 条提交接通驱动、clang 后端与 demo，编译链跑通'],
            ['D3 · #9', '付林轩', '5 条提交补齐回归测试、验证日志与正式设计文档'],
        ],
        body_size=13.5, header_size=13.5,
    )

    s.rect(6.48, 5.10, 6.20, 1.60, fill='tint')
    s.rect(6.48, 5.10, 0.08, 1.60, fill='accent')
    s.text(6.74, 5.20, 5.80, 1.42, [
        Para([Run('组长周禹佟（A）', 13.8, FONT_SANS, 'accent', True), Run(' 负责仓库初始化、词法全链路、PR 审核合并及收尾网页实验台。', 13.5, FONT_SANS, 'body')], space_after=6),
        Para([Run('任务管理方式：', 13.8, FONT_SANS, 'ink', True), Run('未用 GitHub Issues，三轮顺序与接口约定写在 doc/team/ 文档中，完整截图已放入 Word 报告。', 13.5, FONT_SANS, 'body')]),
    ], line_spacing=1.28)
    s.set_notes('过程管理方面，我们四个人按 A、B、C、D 三轮交替推进，前一个人合入主线，下一个人再拉取接着开发。左边是 GitHub 真实的贡献者活跃度页面，四位同学都有连续提交。右边是第三轮最关键的三个 PR 里程碑：徐亦尘的 B3 交出完整前端，经过组长 Approved 合并；我的 C3 分 13 次提交接通整个编译链；付林轩的 D3 补齐回归测试和文档。我们没有用 Issues，而是用 doc/team 目录里的协作顺序表和分工文档对齐接口，详细截图都放进了 Word 报告。')

    # P14 GenAI 说明 + 交棒现场演示
    s = deck.slide()
    chrome(s, 14, 'Part 3', '刘夏', '语义、IR、测试与协作', p3_steps, 4)
    header(s, 'GenAI 使用情况说明：AI 辅助提效，核心与验证团队把关', '按照课程规范，如实说明开发过程中用到的 AI 工具、具体用途以及团队承担的工作。')

    s.rect(0.65, 2.06, 5.82, 3.72, fill='white', line='hairline', line_pt=0.9)
    s.rect(0.65, 2.06, 5.82, 0.08, fill='accent')
    s.text(0.92, 2.28, 5.30, 0.42, Run('AI 辅助环节（OpenAI Codex / Claude）', 16.5, FONT_SANS, 'accent', True))
    ai_pts = [
        '1. 编写网页实验台界面、四阶段会话接口，辅助调试 Dockerfile。',
        '2. 排查路径重名、深层嵌套等边界情况，补充自动化回归测试用例。',
        '3. 协助梳理设计文档结构、核对证据截图并做中文排版润色。',
    ]
    for i, txt in enumerate(ai_pts):
        s.text(0.92, 2.86 + i * 0.90, 5.30, 0.80, Run(txt, 14.5, FONT_SANS, 'body'), line_spacing=1.30)

    s.rect(6.85, 2.06, 5.83, 3.72, fill='tint')
    s.rect(6.85, 2.06, 5.83, 0.08, fill='ink')
    s.text(7.12, 2.28, 5.30, 0.42, Run('团队成员主导与把关', 16.5, FONT_SANS, 'ink', True))
    hum_pts = [
        '1. 理解并核对词法自动机、规范 LR(1)、作用域与 IR 翻译算法。',
        '2. 逐条对照课程 37 条文法规则、悬空 else 约定与报错逻辑。',
        '3. 按三轮 PR 完成模块联调，在 Docker 与浏览器逐项实测验收。',
    ]
    for i, txt in enumerate(hum_pts):
        s.text(7.12, 2.86 + i * 0.90, 5.30, 0.80, Run(txt, 14.5, FONT_SANS, 'body'), line_spacing=1.30)

    handoff(s, 'PPT 主体汇报到此结束，下面请付林轩打开网页实验台，用 3 分钟现场演示完整编译过程。')
    s.set_notes('最后按要求透明说明 GenAI 的使用情况。我们在开发和收尾阶段使用了 OpenAI Codex 和 Claude 作为辅助工具，主要帮我们写网页实验台的前后端代码、补边界测试用例，以及整理文档排版。但核心的算法核对、37 条文法逐条验证、分阶段 PR 联调和最终 Docker 实测，全部由我们四个人自己审核跑通。主体汇报到这里结束，下面请付林轩为大家做 3 分钟现场演示。')

    # P15 现场演示
    s = deck.slide()
    chrome(s, 15, '现场演示', '付林轩', '四步网页实机演示', ['生成器与报告', '四步编译运行', '实时报错'], 1)
    header(s, '现场演示：打开网页实验台，四次点击看完整编译过程', '启动命令：docker compose up -d --build web   →   浏览器打开 http://127.0.0.1:8080')

    s.image(EVID / 'flow.png', 0.65, 1.98, 12.03, 1.00, align_h='ctr', align_v='ctr', border='hairline')

    demo_steps = [
        ('动作 1 · 看分析器生成', '切到“分析器生成”页，看规则文件，点击生成并打开离线构造报告。'),
        ('动作 2 · 跑完整 demo.mc', '切回实验台选 demo.mc、输入 5，连点四次看 Token → AST → IR → 15/120/1。'),
        ('动作 3 · 测实时报错', '故意加非法字符或删分号，演示精准行列报错并停在当前阶段。'),
    ]
    for i, (t, b) in enumerate(demo_steps):
        yy = 3.16 + i * 1.22
        if i:
            s.hline(0.65, yy - 0.12, 6.42, 'hairline', 0.6)
        s.text(0.65, yy, 6.42, 0.38, Run(t, 16, FONT_SANS, 'accent', True))
        s.text(0.65, yy + 0.40, 6.42, 0.72, Run(b, 14, FONT_SANS, 'body'), line_spacing=1.28)

    s.image(EVID / 'result-output.png', 7.36, 3.18, 5.32, 3.52, align_h='ctr', align_v='ctr', border='hairline')
    s.set_notes('大家好，我是付林轩，接下来由我做 3 分钟现场演示。我们已经用一条 docker compose 命令在本地启动了网页实验台。演示分三步：第一步切到“分析器生成”页，给大家看规则文件和生成的离线构造报告；第二步回到“编译实验台”，载入完整演示程序 demo.mc，输入 5，点四次按钮，大家可以看到顶部流程条一步步推进，依次出现 86 个 Token、可视化语法树、LLVM IR，以及右下角这样的原生程序运行输出 15、120、1；第三步故意改错代码，展示词法或语法的精准行列报错。现在我切到浏览器开始实机操作。')

    # P16 结束页
    s = deck.slide('ink')
    s.rect(0.65, 0.62, 0.9, 0.06, fill='accent_bright')
    s.text(0.65, 0.80, 8.0, 0.38, Run('编译原理期末项目答辩 · 第四组（2026）', 13.5, FONT_SANS, 'accent_bright', True))

    s.text(0.65, 2.00, 12.03, 1.15, Run('规则进，程序出', 44, FONT_SANS, 'white', True))
    s.text(0.65, 3.24, 10.5, 0.62, Run('感谢各位老师和同学聆听，欢迎进入现场演示与提问环节！', 19, FONT_SANS, 'paper'))

    s.hline(0.65, 4.35, 12.03, 'dark_rule', 0.8)

    s.text(0.65, 4.62, 5.8, 0.38, Run('第四组成员', 13.5, FONT_SANS, 'accent_bright', True))
    s.text(0.65, 5.06, 2.8, 1.10, Run('周禹佟（2453727）\n刘夏（2250679）', 15, FONT_SANS, 'white'), line_spacing=1.55)
    s.text(3.60, 5.06, 2.8, 1.10, Run('徐亦尘（2453745）\n付林轩（2453726）', 15, FONT_SANS, 'white'), line_spacing=1.55)

    s.text(6.80, 4.62, 5.88, 0.38, Run('公开仓库与核验', 13.5, FONT_SANS, 'accent_bright', True))
    s.text(6.80, 5.06, 5.88, 1.15, [
        Para([Run('https://github.com/revival-of-hope/minic-compiler', 13, FONT_MONO, 'white')], space_after=10),
        Para([Run('Thompson / 最小 DFA · 规范 LR(1) · LLVM IR + clang · 91 项通过', 13.5, FONT_SANS, 'paper')]),
    ])

    s.hline(0.65, 6.90, 12.03, 'dark_rule', 0.7)
    s.text(0.65, 6.96, 9.5, 0.32, Run('mini-C 编译器生成器与编译器 · 答辩结束', 10.5, FONT_SANS, 'muted'), valign='ctr')
    s.text(10.8, 6.96, 1.88, 0.32, [Run('16', 10.5, FONT_MONO, 'white', True), Run(f' / {TOTAL}', 10.5, FONT_MONO, 'muted')], align='r', valign='ctr')
    s.set_notes('以上就是我们第四组的全部汇报与现场演示，感谢各位老师和同学，欢迎大家提问指正！')

    deck.save(OUT)
    print(f'Saved {OUT} ({OUT.stat().st_size} bytes, {len(deck.slides)} slides)')


if __name__ == '__main__':
    build()
