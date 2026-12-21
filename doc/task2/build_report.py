from pathlib import Path
import json
from PIL import Image
from docx import Document
from docx.shared import Mm, Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / 'doc/task2/evidence'
OUTPUT = ROOT / 'doc/Program_Design.docx'

ACCENT_HEX = '1B6B4A'
DARK_HEX = '1E293B'
MUTED_HEX = '5B6470'
HEADER_BG = 'EDF5F0'
BORDER_HEX = 'D4DCE2'
CODE_BG = 'F6F8FA'

ACCENT = RGBColor(0x1B, 0x6B, 0x4A)
DARK = RGBColor(0x1E, 0x29, 0x3B)
TEXT = RGBColor(0x1F, 0x23, 0x28)
MUTED = RGBColor(0x5B, 0x64, 0x70)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Mm(210), Mm(297)
sec.top_margin = sec.bottom_margin = Mm(22)
sec.left_margin = sec.right_margin = Mm(22)
sec.header_distance = sec.footer_distance = Mm(10)
sec.different_first_page_header_footer = True
CONTENT_W = 6.53


def set_style_font(style, size, east='宋体', bold=False, color=TEXT):
    style.font.name = 'Times New Roman'
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = color
    rfonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    rfonts.set(qn('w:eastAsia'), east)
    for k in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme'):
        rfonts.attrib.pop(qn('w:' + k), None)


set_style_font(doc.styles['Normal'], 11, '宋体', False, TEXT)
set_style_font(doc.styles['Title'], 22, '黑体', True, DARK)
set_style_font(doc.styles['Subtitle'], 13, '黑体', False, ACCENT)
set_style_font(doc.styles['Heading 1'], 15, '黑体', True, ACCENT)
set_style_font(doc.styles['Heading 2'], 12.5, '黑体', True, DARK)
set_style_font(doc.styles['Caption'], 9.5, '宋体', False, MUTED)

normal_pf = doc.styles['Normal'].paragraph_format
normal_pf.line_spacing = 1.25
normal_pf.space_before, normal_pf.space_after = Pt(0), Pt(5)
normal_pf.widow_control = True

for name, sb, sa in [('Heading 1', 14, 6), ('Heading 2', 10, 4)]:
    pf = doc.styles[name].paragraph_format
    pf.space_before, pf.space_after = Pt(sb), Pt(sa)
    pf.keep_with_next = True
    pf.keep_together = True

doc.styles['Caption'].paragraph_format.space_before = Pt(3)
doc.styles['Caption'].paragraph_format.space_after = Pt(4)
for bdr in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr'):
    bdr.getparent().remove(bdr)


def add_field(p, instr, cached=''):
    for typ in ('begin', 'separate', 'end'):
        r = OxmlElement('w:r')
        fc = OxmlElement('w:fldChar')
        fc.set(qn('w:fldCharType'), typ)
        r.append(fc)
        p._p.append(r)
        if typ == 'begin':
            r = OxmlElement('w:r')
            t = OxmlElement('w:instrText')
            t.set(qn('xml:space'), 'preserve')
            t.text = f' {instr} '
            r.append(t)
            p._p.append(r)
        elif typ == 'separate' and cached:
            p.add_run(cached)


numbering = doc.part.numbering_part.element
abstract = OxmlElement('w:abstractNum')
abstract.set(qn('w:abstractNumId'), '50')
for lvl in (0, 1):
    item = OxmlElement('w:lvl')
    item.set(qn('w:ilvl'), str(lvl))
    for k, v in [('start', '1'), ('numFmt', 'decimal'), ('lvlText', '%1' if lvl == 0 else '%1.%2'), ('lvlJc', 'left')]:
        n = OxmlElement('w:' + k)
        n.set(qn('w:val'), v)
        item.append(n)
    ppr = OxmlElement('w:pPr')
    tabs = OxmlElement('w:tabs')
    stop = OxmlElement('w:tab')
    stop.set(qn('w:val'), 'num')
    stop.set(qn('w:pos'), '520' if lvl else '380')
    tabs.append(stop)
    ppr.append(tabs)
    ind = OxmlElement('w:ind')
    ind.set(qn('w:left'), '520' if lvl else '380')
    ind.set(qn('w:hanging'), '520' if lvl else '380')
    ppr.append(ind)
    item.append(ppr)
    abstract.append(item)
numbering.append(abstract)
num = OxmlElement('w:num')
num.set(qn('w:numId'), '50')
ref = OxmlElement('w:abstractNumId')
ref.set(qn('w:val'), '50')
num.append(ref)
numbering.append(num)


def add_p_border(p, edge='bottom', color=ACCENT_HEX, sz='8', space='4'):
    ppr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    b = OxmlElement('w:' + edge)
    for k, v in [('val', 'single'), ('sz', sz), ('space', space), ('color', color)]:
        b.set(qn('w:' + k), v)
    pbdr.append(b)
    ppr.append(pbdr)


def heading(text, level=1):
    p = doc.add_heading(text, level)
    ppr = p._p.get_or_add_pPr()
    numpr = OxmlElement('w:numPr')
    ilvl = OxmlElement('w:ilvl')
    ilvl.set(qn('w:val'), str(level - 1))
    nid = OxmlElement('w:numId')
    nid.set(qn('w:val'), '50')
    numpr.append(ilvl)
    numpr.append(nid)
    ppr.append(numpr)
    if level == 1:
        add_p_border(p, 'bottom', BORDER_HEX, '6', '4')
    return p


def para(text, style=None):
    return doc.add_paragraph(text, style)


def link(p, label, url):
    rel = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement('w:hyperlink')
    h.set(qn('r:id'), rel)
    r = OxmlElement('w:r')
    rpr = OxmlElement('w:rPr')
    c = OxmlElement('w:color')
    c.set(qn('w:val'), ACCENT_HEX)
    rpr.append(c)
    u = OxmlElement('w:u')
    u.set(qn('w:val'), 'single')
    rpr.append(u)
    r.append(rpr)
    t = OxmlElement('w:t')
    t.text = label
    r.append(t)
    h.append(r)
    p._p.append(h)


def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for col, w in zip(t.columns, widths):
        col.width = Inches(w)
    for i, h in enumerate(headers):
        t.rows[0].cells[i].text = h
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
    for row_vals in rows:
        tr = t.add_row()
        tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        for cell, val in zip(tr.cells, row_vals):
            cell.text = str(val)
    for ridx, row in enumerate(t.rows):
        for cidx, cell in enumerate(row.cells):
            cell.width = Inches(widths[cidx])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr = cell._tc.get_or_add_tcPr()
            bdrs = OxmlElement('w:tcBorders')
            for edge in ('top', 'left', 'bottom', 'right'):
                b = OxmlElement('w:' + edge)
                sz = '8' if (ridx == 0 and edge in ('top', 'bottom')) else '4'
                col_hex = ACCENT_HEX if (ridx == 0 and edge == 'bottom') else BORDER_HEX
                for k, v in [('val', 'single'), ('sz', sz), ('color', col_hex)]:
                    b.set(qn('w:' + k), v)
                bdrs.append(b)
            tcpr.append(bdrs)
            mar = OxmlElement('w:tcMar')
            for edge, val in [('top', '70'), ('bottom', '70'), ('left', '100'), ('right', '100')]:
                m = OxmlElement('w:' + edge)
                m.set(qn('w:w'), val)
                m.set(qn('w:type'), 'dxa')
                mar.append(m)
            tcpr.append(mar)
            if ridx == 0:
                shd = OxmlElement('w:shd')
                shd.set(qn('w:fill'), HEADER_BG)
                tcpr.append(shd)
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.1
                p.paragraph_format.keep_with_next = ridx == 0
                for run in p.runs:
                    run.font.size = Pt(10)
                    run.bold = ridx == 0
                    run.font.color.rgb = DARK if ridx == 0 else TEXT
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return t


def code_block(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.left_indent = Inches(0.12)
    p.paragraph_format.keep_together = True
    run = p.add_run(text)
    run.font.name = 'Menlo'
    run.font.size = Pt(8.8)
    run.font.color.rgb = DARK
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), '宋体')
    ppr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), CODE_BG)
    ppr.append(shd)
    pbdr = OxmlElement('w:pBdr')
    left = OxmlElement('w:left')
    for k, v in [('val', 'single'), ('sz', '18'), ('space', '8'), ('color', ACCENT_HEX)]:
        left.set(qn('w:' + k), v)
    pbdr.append(left)
    ppr.append(pbdr)
    return p


fig_idx = 0
figures = []


def figure(filename, title, source=None, width=CONTENT_W, max_height=4.8):
    global fig_idx
    fig_idx += 1
    img_path = EVIDENCE / filename
    w, h = Image.open(img_path).size
    target_w = min(width, max_height * w / h)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = True
    shape = p.add_run().add_picture(str(img_path), width=Inches(target_w))
    shape._inline.docPr.set('descr', title)
    cap = doc.add_paragraph(style='Caption')
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.add_run('图 ')
    add_field(cap, 'SEQ Figure \\* ARABIC', str(fig_idx))
    cap.add_run('  ' + title)
    cap.paragraph_format.keep_with_next = bool(source)
    if source:
        sp = doc.add_paragraph(style='Caption')
        sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(6)
        link(sp, source[0], source[1])
    figures.append(dict(number=fig_idx, file=filename, title=title, width=round(target_w, 3)))


hp = sec.header.paragraphs[0]
hp.text = 'mini-C 编译器生成器与编译器  |  程序设计文档'
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
for r in hp.runs:
    r.font.size = Pt(9)
    r.font.color.rgb = MUTED

fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.add_run('第 ')
add_field(fp, 'PAGE', '1')
fp.add_run(' 页')
for r in fp.runs:
    r.font.size = Pt(9)
    r.font.color.rgb = MUTED

# 封面
bar = para('')
bar.paragraph_format.space_after = Pt(18)
add_p_border(bar, 'top', ACCENT_HEX, '24', '2')

for text, style, sa in [
    ('编译原理期末项目（2026）', 'Subtitle', 8),
    ('mini-C 编译器生成器与编译器', 'Title', 6),
    ('程序设计文档', 'Title', 14),
]:
    p = para(text, style)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(sa)

meta = para('第四组    周五 1–2 节    2026 年 12 月 21 日')
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta.paragraph_format.space_after = Pt(16)
meta.runs[0].font.color.rgb = MUTED

table(['成员', '姓名', '学号', 'GitHub 账号', '主要职责'], [
    ['A（组长）', '周禹佟', '2453727', 'revival-of-hope', '词法算法、生成器主流程、项目整合'],
    ['B', '徐亦尘', '2453745', 'Crayon327', '文法解析、规范 LR(1)、语法生成与报告'],
    ['C', '刘夏', '2250679', 'Catherine-Liu2004', '语义检查、LLVM IR、驱动与 clang 后端'],
    ['D', '付林轩', '2453726', 'mizusawa-matsuri937', 'AST 可视化、Docker、全量测试与文档'],
], [0.85, 0.8, 0.85, 1.55, 2.48])

abs_h = para('摘要')
abs_h.runs[0].bold = True
abs_h.runs[0].font.color.rgb = ACCENT
abs_h.paragraph_format.space_before = Pt(8)
para('本项目实现了一套语言无关的词法与语法分析器生成器（ccgen），并用它为课程定义的 mini-C 子集构建完整编译器（minic）。词法生成依次采用正规式递归下降解析、Thompson 构造、子集法与等价状态划分；语法生成采用规范 LR(1) 构造分析表并同步生成抽象语法树。')
para('前端产出可独立运行的词法与语法分析器、二元式记号表和可视化 AST；后端先做作用域与整型范围检查，再直接输出文本 LLVM IR，最后调用 clang 完成优化、汇编与链接。项目同时提供 Docker 统一环境与四阶段逐步编译网页实验台，每次点击只推进一个阶段并保留前序产物。截至 2026 年 12 月 21 日，91 项自动化回归测试全部通过。')
kw = para('关键词：编译器生成器；有限自动机；规范 LR(1)；抽象语法树；LLVM IR；逐步编译')
kw.runs[0].font.size = Pt(10)
kw.runs[0].font.color.rgb = MUTED

repo_p = para('项目仓库：')
repo_p.paragraph_format.space_before = Pt(6)
link(repo_p, 'https://github.com/revival-of-hope/minic-compiler', 'https://github.com/revival-of-hope/minic-compiler')
doc.add_page_break()

# 目录
toc_title = para('目录', 'Title')
toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
toc_title.paragraph_format.space_after = Pt(12)
toc_p = para('')
add_field(toc_p, 'TOC \\o "1-2" \\h \\z \\u', '请在 Word 中右键更新目录域')
doc.add_page_break()

# 1 解决方案整体介绍
heading('解决方案整体介绍')
heading('项目任务与语言范围', 2)
para('课程期末项目要求实现两类核心工具：一是读取语言规则、自动输出词法和语法分析器的编译器生成器；二是利用生成的分析器编译 mini-C 源程序，保存单词内部表达、可视化抽象语法树（AST）与中间代码，并对错误源码报错。优化与机器码生成属于可选扩展，演示程序需覆盖变量声明、赋值、条件分支、循环和输入输出。[1]')
para('团队选择 Python 标准库实现全部编译逻辑（零第三方业务依赖），语法分析采用规范 LR(1)，中间代码采用 LLVM IR，后端接入 clang 完成优化与可执行程序生成，并使用 Docker 统一跨平台运行环境。语言范围严格对照课程附录的 37 条原始产生式：支持 int 变量、复合语句、if/else、while、read/write、加减乘除与六种关系运算，并支持 // 单行注释。乘除优先级高于加减且同级左结合，关系运算不支持连续比较，else 与最近的未匹配 if 配对。')

table(['课程要求', '对应实现模块', '可观察输出'], [
    ['词法经典算法', 'ccgen/regex.py、nfa.py、dfa.py、lexspec.py', '正规式 → NFA → DFA → 最小 DFA 与独立 lexer.py'],
    ['语法分析器生成', 'ccgen/grammar.py、lr1.py、parser_template.py', '规范 LR(1) 分析表、独立 parser.py 与构造报告'],
    ['中间表达与可视化', 'minic/astviz.py、minic/irgen.py', 'tokens.txt/json、离线 SVG 语法树、文本 LLVM IR'],
    ['优化与机器码生成', 'minic/backend.py（调用 clang）', '优化后 IR、汇编代码、可执行程序与运行结果'],
    ['交互展示与演示', 'minic/web.py、web/、Dockerfile', '四阶段逐步编译网页实验台、产物 ZIP 导出'],
], [1.25, 2.55, 2.73])

heading('两层解耦架构与接口契约', 2)
para('系统把“根据规则造分析器”和“用分析器编程序”分成彼此独立的两层。上层 ccgen 只处理规则文件，不写死任何 mini-C 关键字或语法节点，产出 lexer.py、parser.py、两份 JSON 分析表和 report.html。下层 minic 通过路径加载生成的独立分析器，得到 Token 序列与 AST 后，再执行 mini-C 专用的语义检查、LLVM IR 翻译与后端编译。网页实验台复用同一套模块，只是把执行节奏拆成四次点击，方便答辩逐步讲解。[2]')
code_block(
    '阶段 1（离线生成）：minic.lex + minic.grammar  ──▶  ccgen  ──▶  lexer.py / parser.py / report.html\n'
    '阶段 2（在线编译）：demo.mc  ──▶  Token  ──▶  AST  ──▶  语义检查  ──▶  LLVM IR  ──▶  clang  ──▶  原生程序'
)
table(['模块', '输入与输出', '主要职责'], [
    ['ccgen', '词法/语法规则 → 独立分析器与构造报告', '实现自动机、规范 LR(1) 与代码模板渲染'],
    ['生成的 lexer/parser', '源程序文本 → Token 列表 → AST', '仅依赖 Python 标准库，可脱离仓库独立运行'],
    ['minic.semantic', 'AST → 诊断列表 + 变量存储槽标注', '作用域查找、重复声明检查与 32 位整型范围校验'],
    ['minic.irgen', '标注后的 AST → 文本 LLVM IR', '直接生成 SSA 表达式、控制流基本块与 I/O 调用'],
    ['minic.backend', 'LLVM IR → 优化 IR、汇编与可执行文件', '按优化级别调用 clang 并透传程序标准输入输出'],
    ['minic.web / web', '单次点击请求 → 对应阶段产物', '维护会话状态与前序产物，支持回看与导出 ZIP'],
], [1.25, 2.45, 2.83])
para('为了证明生成器真正语言无关，测试套件中另备一套四则计算器规则（calc.lex 与 calc.grammar），在不改一行生成器代码的前提下即可生成可运行的计算器前端。')

# 2 系统设计与核心算法
heading('系统设计与核心算法')
heading('词法分析器生成', 2)
para('词法生成器分为正规式解析、Thompson 构造、子集法确定化与等价状态最小化四步，不借助 Python 内置 re 模块。')
para('第一步，RegexParser 用递归下降解析每条词法规则，识别字符类、取反字符类、转义、连接、选择以及 *、+、? 重复，生成抽象正规式节点。第二步，NFA.fragment 按 Thompson 算法为每个子表达式建立唯一入口与出口：字符类连带符号边，连接用 ε 边串接，选择用 ε 边分叉合流，闭包增加跳过和回环边。多条规则并联到同一初态，接受态附带规则编号以保留声明优先级；能接受空串的规则在生成阶段直接拒绝，防止扫描卡死。')
para('第三步，determinize() 用子集法把 NFA 状态集合映射为 DFA 状态，初态是 NFA 初态的 ε 闭包，随后按字符集逐个计算 move 与闭包；若某子集同时包含多条规则的接受态，则按规则先后取编号最小者。第四步，minimize() 先按接受记号初分状态组，再按每个字符转移到的目标组号反复细化，直到分组不再变化，最后用 BFS 规范编号确保重复生成结果一致。')
para('字符表覆盖 ASCII 0–127 与 OTHER 类别，因此 //[^\\n]* 可自然跳过包含中文的注释。对当前 mini-C 的 27 条规则（25 种有效记号与 2 种 %skip 空白/注释规则），构造统计为：NFA 177 个状态 → DFA 48 个状态 → 最小 DFA 44 个状态。')
para('扫描器运行时沿最小 DFA 推进并不断记录最后一次到达接受态的位置，无路可走时回退到最近接受点，实现最长匹配；同长度时由最小 DFA 接受规则编号决定顺序，因此 int 命中关键字而 integer 识别为标识符，>= 不会被拆成两个符号。遇到非法字符时记录 L001 与准确行列号，跳过该字符继续扫描，一次暴露全部词法错误，同时阻断后续语法分析。')

heading('规范 LR(1) 语法分析器生成', 2)
para('read_grammar 读取上下文无关文法，记录每条产生式的编号、左部、右部和 AST 构造动作，并在最前面加入增广产生式 S\' → S，使课程 37 条原始产生式在表中对应 38 条记录。构造动作写成 Node(field=$1) 或 [$1, *$2] 等声明式模板，生成时解析为结构化数据，运行时由微型求值器执行，不调用 eval。')
code_block(
    'Program -> StatementList                => Program(body=$1)\n'
    'VarDecl -> int IDENT = Expr ;           => VarDecl(name=$2, init=$4)\n'
    'AddExpr -> AddExpr + Term               => BinaryOp(op=$2, left=$1, right=$3)\n'
    'IfStmt  -> if ( Expr ) Statement else Statement  => If(cond=$3, then=$5, else=$7)'
)
para('在分析方法上，项目选用规范 LR(1) 而非 LL(1) 或 LALR(1)。LL(1) 需要手工改写消除全部左递归，会破坏附录产生式对应关系和算术左结合性；LALR(1) 合并相同核心的状态后可能在报错前多走一步归约，使报错期望集合偏大。规范 LR(1) 原样保留全部 37 条规则，构造 264 个状态耗时极短，且在出错瞬间就能给出精确的期望记号集合。')
para('构造过程先通过不动点迭代算出全部非终结符的 FIRST 集与可空集 nullable，再从初始项目 [S\' → · S, $] 出发反复求 closure 与 goto。当点后是非终结符 B 时，把 B 的所有产生式加入闭包，新向前看符号取 FIRST(βa)。建表时将终结符转移写入 ACTION 的 shift，归约项目按向前看写入 reduce，增广完成项目遇 $ 写入 accept，非终结符转移写入 GOTO。')
para('遇到冲突时生成器不作隐式猜测：只有规则文件显式写明 %prefer shift else 时，才在移进-归约冲突处采用移进。整张 264 状态分析表中仅有状态 251 与 256 两处悬空 else 冲突按此消解，从而满足“else 与最近未匹配 if 配对”的要求；任何未声明的冲突或归约-归约冲突都会立即列出所在状态与全部 LR(1) 项目并中止生成。')

heading('语义检查、AST 可视化与 LLVM IR 生成', 2)
para('语法分析产出的 AST 用嵌套字典和列表表达，每个节点保留 type、line、col 及语义字段。astviz.py 用显式栈迭代遍历 AST，同时导出文本树、DOT 文件和离线单文件 HTML/SVG；网页端在此基础上增加了画布适应、缩放与点击节点定位源码的功能。')
para('语义检查（minic/semantic.py）用作用域字典栈管理变量生命周期：查找变量从内层向外层搜索，重复声明只检查当前层；声明带初始化表达式时先查右部再登记变量名，支持内层代码块合法遮蔽外层同名变量。检查通过的每个变量声明都会绑定唯一 _slot 存储名（如 a.addr、a.addr.1），避免内层与外层同名变量在 IR 中共用地址。全部检查采用显式工作栈实现，遇到深层嵌套表达式也不会触发 Python 递归上限。')

table(['诊断码', '检查条件', '处理方式'], [
    ['L001', '源码出现规则之外的非法字符', '记录行列，跳过单字符继续扫描并阻断后续阶段'],
    ['P001', '当前记号在 LR(1) ACTION 表中无合法动作', '报告实际记号、精确期望集与位置，停止建树'],
    ['S001', '读取、赋值或 read 使用了未声明变量', '按行列收集诊断，阻断 IR 生成'],
    ['S002', '同一作用域内重复声明同名变量', '按行列收集诊断，阻断 IR 生成'],
    ['S003', '整数字面量超过 32 位有符号上界 2147483647', '去前导零后按长度与字典序比较，阻断 IR 生成'],
], [0.75, 2.55, 3.23])

para('IR 生成器（minic/irgen.py）直接从绑定好 _slot 的 AST 输出合法文本 LLVM IR。所有变量的 alloca 统一收集到 main 函数的 entry 块开头，初始化与赋值仍按源码顺序执行，未初始化变量默认置 0。表达式按后序生成 SSA 临时名 %t1、%t2……，加减乘除对应 add、sub、mul、sdiv；关系运算用有符号 icmp 产出 i1，再经 zext 扩成 i32 的 0 或 1，使所有表达式类型统一。')
para('条件判断将 i32 与 0 比较，非零为真。if 语句拆成 then、可选 else 与 end 基本块；while 语句拆成 cond、body 与 end 基本块，循环体结尾跳回 cond。read 和 write 分别调用标准库 scanf 与 printf，格式串以模块私有常量定义，不写死目标平台 triple，由本机或容器中的 clang 自动补全。')

# 3 系统实现与逐步运行界面
heading('系统实现与逐步运行界面')
heading('核心算法代码实现', 2)
para('以下摘录仓库中子集法/最小化、规范 LR(1) 闭包建表及 LLVM IR 表达式翻译三段关键实现，均仅使用 Python 标准库。')
para('（1）子集法确定化与最小化核心（ccgen/dfa.py）：')
code_block(
    'def determinize(nfa):\n'
    '    states = [nfa.closure([nfa.start])]\n'
    '    ids, trans, accept = {states[0]: 0}, [], {}\n'
    '    for i, subset in enumerate(states):\n'
    '        rules = [nfa.accept[s] for s in subset if s in nfa.accept]\n'
    '        if rules:\n'
    '            accept[i] = min(rules)\n'
    '        row = {}\n'
    '        for symbol in ALPHABET:\n'
    '            target = nfa.move(subset, symbol)\n'
    '            if target:\n'
    '                if target not in ids:\n'
    '                    ids[target] = len(states)\n'
    '                    states.append(target)\n'
    '                row[symbol] = ids[target]\n'
    '        trans.append(row)\n'
    '    return DFA(trans, accept)'
)
para('（2）规范 LR(1) 闭包与向前看传播（ccgen/lr1.py）：')
code_block(
    'def closure(seed):\n'
    '    found, todo = set(seed), deque(sorted(seed))\n'
    '    while todo:\n'
    '        pid, dot, lookahead = todo.popleft()\n'
    '        rhs = productions[pid][\'rhs\']\n'
    '        if dot == len(rhs) or rhs[dot] not in by_lhs:\n'
    '            continue\n'
    '        for next_pid in by_lhs[rhs[dot]]:\n'
    '            for terminal in sorted(first_sequence(rhs[dot + 1:] + [lookahead])):\n'
    '                item = next_pid, 0, terminal\n'
    '                if item not in found:\n'
    '                    found.add(item)\n'
    '                    todo.append(item)\n'
    '    return frozenset(found)'
)
para('（3）表达式到 LLVM IR 的迭代翻译（minic/irgen.py）：')
code_block(
    'def expression(self, node):\n'
    '    pending, values = [(node, False)], []\n'
    '    arithmetic = {\'+\': \'add\', \'-\': \'sub\', \'*\': \'mul\', \'/\': \'sdiv\'}\n'
    '    predicates = {\'<\': \'slt\', \'>\': \'sgt\', \'==\': \'eq\', \'!=\': \'ne\', \'<=\': \'sle\', \'>=\': \'sge\'}\n'
    '    while pending:\n'
    '        current, ready = pending.pop()\n'
    '        kind = current[\'type\']\n'
    '        if kind == \'Number\':\n'
    '            values.append(current[\'value\'].lstrip(\'0\') or \'0\')\n'
    '        elif kind == \'Identifier\':\n'
    '            values.append(self.value(f"load i32, ptr %{current[\'_slot\']}"))\n'
    '        elif not ready:\n'
    '            pending.extend([(current, True), (current[\'right\'], False), (current[\'left\'], False)])\n'
    '        else:\n'
    '            right, left = values.pop(), values.pop()\n'
    '            op = current[\'op\']\n'
    '            if op in arithmetic:\n'
    '                values.append(self.value(f\'{arithmetic[op]} i32 {left}, {right}\'))\n'
    '            else:\n'
    '                cmp_v = self.value(f\'icmp {predicates[op]} i32 {left}, {right}\')\n'
    '                values.append(self.value(f\'zext i1 {cmp_v} to i32\'))\n'
    '    return values[0]'
)

heading('编译器驱动、路径保护与 Docker 环境', 2)
para('命令行驱动（minic/__main__.py）按词法、语法、语义与 IR、后端的顺序执行，支持 --stop-after tokens/ast/ir 停在指定阶段，--run 将标准输入输出直接交给生成的可执行程序，编译诊断统一写往 stderr。生成器与驱动在写入任何文件前都会统一校验输入输出路径，用 resolve 与 samefile 识别符号链接和硬链接冲突，避免误覆盖规则文件或源代码；如果 clang 缺失或构建失败，已经生成的 Token、AST 与原始 IR 会完整保留。')
table(['退出码', '含义', '典型场景'], [
    ['0', '执行成功', '分析器生成、编译或演示运行完成'],
    ['1', '源程序错误', '词法非法字符、语法不匹配、语义诊断'],
    ['2', '规则、参数或路径错误', '文法含未声明冲突、输入输出重名冲突'],
    ['3', '后端工具错误', 'clang 不可用或链接阶段失败'],
], [0.75, 1.7, 4.08])
para('为了消除不同同学电脑上 Python、clang 与系统链接库的差异，项目用 Dockerfile 基于 Python 3.13.7 slim-bookworm 预装 Debian clang-16，并以非 root 用户运行。compose.yaml 把源码目录只读挂载到 /workspace：compiler 服务禁用容器网络并将产物写到宿主 out/；web 服务在宿主回环地址 127.0.0.1:8080 提供网页实验台。')
code_block(
    'docker compose build                                # 首次构建镜像\n'
    'docker compose run --rm -T compiler test            # 运行全量 91 项测试\n'
    'printf \'5\\n\' | docker compose run --rm -T compiler demo  # 命令行一键演示\n'
    'docker compose up -d --build web                    # 启动 http://127.0.0.1:8080 网页实验台'
)

heading('逐步编译网页实验台与运行截图', 2)
para('为了让答辩过程更直观，项目在命令行之外提供了一套基于标准库 http.server 的网页实验台（minic/web.py 与 web/）。网页把一次编译拆成四次点击：首次点击提交源码、输入与优化级别并只执行词法分析；后续每次点击仅携带会话 ID，复用前序产物依次推进语法分析、语义检查与 IR 生成、clang 编译运行。顶部流程条随进度切换为旋转、对勾或错误图标，已完成阶段可随时回看，修改源码后自动重置到词法阶段，导出结果按当前进度打包 ZIP。')
table(['点击次序', '后端实际执行的工作', '本步新增产物'], [
    ['第 1 次', '仅调用生成的 lexer.py 扫描源码', 'tokens.txt、tokens.json'],
    ['第 2 次', '复用已有 Token，调用 parser.py 构造语法树', 'ast.json、ast.txt、ast.html、ast.dot'],
    ['第 3 次', '执行语义检查并生成原始文本 LLVM IR', 'source.ll'],
    ['第 4 次', '调用 clang 优化、汇编、链接并运行程序', '优化 IR、汇编、程序标准输出与退出码'],
], [0.85, 2.75, 2.93])
figure('flow.png', '网页实验台四阶段流程条：词法与语法完成后等待生成中间代码', width=CONTENT_W, max_height=1.05)

para('下面先用两行表达式样例 int x = 1 + 2 * 3; write(x); 展示前三步产物。第 1 次点击只产出 14 个记号，表格展示记号名、种别码、原文、属性和行列，并支持按词素筛选，此时后续阶段尚未运行。')
figure('result-tokens.png', '第 1 次点击后的词法分析结果（Token 内部表达表）', ('来源：本地网页实验台，2026-12-21', 'http://127.0.0.1:8080'), width=5.6, max_height=4.7)

para('第 2 次点击消费已有 Token 建出 AST。可以看到加号 + 位于根节点，右子树是 2 * 3 的乘法节点，直观体现乘除优先级高于加减；点击任意树节点还能定位到左侧源码对应行列。')
figure('result-ast.png', '第 2 次点击后的可视化抽象语法树（先乘后加）', ('来源：本地网页实验台，2026-12-21', 'http://127.0.0.1:8080'), width=5.5, max_height=4.5)

para('第 3 次点击先通过语义校验，再输出原始 LLVM IR。可以看到 %x.addr = alloca i32 放在 entry 块顶部，随后先算 mul i32 2, 3，再算 add i32 1, %t1 并存入 %x.addr。')
figure('result-ir.png', '第 3 次点击生成的原始 LLVM IR', ('来源：本地网页实验台，2026-12-21', 'http://127.0.0.1:8080'), width=5.6, max_height=4.7)

para('切换到完整演示程序 examples/demo.mc（含变量声明、read 输入、while 循环累加与求阶乘、write 输出和 if/else 奇偶分支），输入 5 并连续点击四次，最终运行输出 15、120、1，退出码 0；分别切换 -O0 与 -O2 优化级别，结果完全一致。')
figure('result-output.png', '完整演示程序 demo.mc 输入 5 后的原生程序执行结果', ('来源：本地网页实验台，2026-12-21', 'http://127.0.0.1:8080'), width=5.6, max_height=3.6)

para('切换到顶部的“分析器生成”页，可以直接浏览词法规则与语法规则、点击重新生成分析器、打开包含完整状态表与冲突消解记录的构造报告，或直接下载独立运行的 lexer.py 与 parser.py。')
figure('web-generator.png', '分析器生成页面：查看规则、触发生成、打开报告与下载独立分析器', ('来源：本地网页实验台，2026-12-21', 'http://127.0.0.1:8080'), width=CONTENT_W, max_height=4.1)

# 4 系统测试与结果分析
heading('系统测试与结果分析')
heading('测试环境与回归汇总', 2)
para('自动化测试全部基于 Python 标准库 unittest 编写，测试中生成的代码与二进制产物均放入临时目录。随着项目进入收尾阶段，自动化测试从 D3 阶段合入时的 77 项核心编译测试扩展为加入 14 项网页接口测试后的 91 项全量回归。2026 年 12 月 21 日在 Docker Linux 环境（Python 3.13.7、Debian clang 16.0.6）实测 91 项全部通过，0 失败、0 错误、0 跳过，耗时 49.844 秒，原始日志保存在 doc/task1/evidence/step-tests.log。')

table(['验证维度', '测试范围与环境', '实测结果'], [
    ['核心编译回归（D3 基线）', '2026-12-20，自动机、LR(1)、前端、IR、后端与路径安全', '77 项全部通过，0 失败 0 跳过'],
    ['全量集成回归（当前）', '2026-12-21，Docker Python 3.13.7 + clang 16.0.6', '91 项全部通过，耗时 49.844 秒，退出码 0'],
    ['浏览器交互验证', 'Chrome 159（1440×1120 桌面与 390×844 移动）', '四步点击、回看、导出 ZIP、错误停止与布局均通过'],
    ['优化等价运行验证', 'demo.mc 输入 5，分别以 -O0 与 -O2 编译运行', '两种优化级别均输出 15、120、1，退出码 0'],
    ['课程文法逐条核对', 'rules/minic.grammar 与课程 PDF 附录对照', '37 条原始产生式逐条一致，0 差异'],
], [1.45, 2.65, 2.43])

heading('核心测试用例设计', 2)
table(['测试类别', '代表性输入或操作', '验证判据'], [
    ['自动机等价性', '(a|b)*abb 与多组边界串', 'NFA、DFA 与最小 DFA 接受结果完全一致，最小 DFA 为 4 状态'],
    ['词法扫描与容错', 'int integer = 10;、>=、中文注释、@/$', '关键字优先、最长匹配、注释跳过；非法字符一次报全 L001'],
    ['语法优先级与歧义', '1+2*3、8/4/2、嵌套 if-else、a<b<c', '先乘后加、同级左结合、else 就近配对、拒绝连续比较'],
    ['生成器通用与防错', '计算器规则、E->E+E 二义文法、越界 $k', '零改码生成计算器前端；未声明冲突立即退出 2 且不写盘'],
    ['语义与作用域', '未声明变量、同层重声明、2147483648、内层遮蔽', '按行列报全 S001–S003；内层同名变量绑定独立 _slot'],
    ['逐步编译边界', '连续四次调用 /api/compile 并统计调用次数', '前三步仅分别调用词法、语法、IR 各一次，第四步才调用 clang'],
    ['产物隔离与恢复', '中途导出 ZIP、改源码后重跑、死循环超时', 'Token 导出 5 文件、IR 导出 10 文件；超时终止后可恢复编译'],
    ['独立运行与路径安全', 'python -I 隔离运行；规则与输出重名/硬链接', '脱离仓库字节一致；路径冲突退出 2 且保留原始输入文件'],
], [1.2, 2.35, 2.98])
para('网页后端测试特别针对逐步边界做了调用计数断言：首次点击只运行 lexer，第二次只运行 parser，第三次只运行语义检查与 IR 生成，前三次均未拉起后端子进程，直到第四次点击才编译并运行可执行程序。')

# 5 团队协作与过程管理
heading('团队协作与过程管理')
heading('公开仓库与成员分工', 2)
para('项目托管在 GitHub 公开仓库，教师与助教可直接访问查看全部源码、提交历史与合并记录。团队共 4 名成员，各人姓名、学号与 GitHub 账号对应关系如下。')
repo_p2 = para('仓库地址：')
link(repo_p2, 'https://github.com/revival-of-hope/minic-compiler', 'https://github.com/revival-of-hope/minic-compiler')

table(['角色', '姓名与学号', 'GitHub 账号（Git 作者名）', '三轮核心任务与交接成果'], [
    ['A（组长）', '周禹佟\n2453727', 'revival-of-hope\n（revival-of-hope）', '初始化与结题；A1 正则/NFA、A2 DFA 最小化、A3 独立 lexer 与路径保护'],
    ['B', '徐亦尘\n2453745', 'Crayon327\n（Crayon）', 'B1 文法与构造动作、B2 FIRST 与规范 LR(1)、B3 独立 parser 与构造报告'],
    ['C', '刘夏\n2250679', 'Catherine-Liu2004\n（Raven）', 'C1 作用域与语义检查、C2 LLVM IR 翻译、C3 编译器驱动与 clang 后端'],
    ['D', '付林轩\n2453726', 'mizusawa-matsuri937\n（mizusawa-matsuri937）', 'D1 离线 AST 可视化、D2 Docker 运行入口、D3 全量集成测试与程序设计文档'],
], [0.78, 0.95, 1.72, 3.08])

heading('任务管理与协作顺序（替代 Issues 材料）', 2)
para('本项目未启用 GitHub 内置 Issues 看板，改用仓库内 doc/team/ 目录下的《协作顺序.md》与 A.md—D.md 四份分工文档管理任务拆解、前置依赖、模块接口与阶段检查命令。整个开发按 A → B → C → D 三轮交替推进，共划分 00 初始化、三轮 12 个功能阶段与 13 结题。每阶段完成后需通过对应检查并通过 Pull Request 合入主线，下一阶段负责人拉取最新主线后再继续开发。')
figure('team-directory.png', '仓库 doc/team/ 目录中的协作顺序表与四人分工文档', width=2.0, max_height=1.8)

heading('仓库贡献者统计与活跃度分析', 2)
para('下图截取自 GitHub 仓库 Contributors 统计页面（按主分支非 merge 提交统计）。四位成员均持续参与了项目开发：Catherine-Liu2004（C）在 C1–C3 阶段分步提交了 21 次代码，mizusawa-matsuri937（D）完成 11 次提交覆盖可视化、容器与全量测试文档，revival-of-hope（A）完成 9 次提交涵盖初始化、词法全链路与收尾网页实验台，Crayon327（B）分 3 个阶段提交完整语法分析器生成器与报告。')
figure('contributors.png', 'GitHub 仓库 Contributors 贡献者统计与活跃度图表', ('来源：GitHub Contributors 页面，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/graphs/contributors'), width=CONTENT_W, max_height=5.0)

heading('Commit 提交历史与开发过程记录', 2)
para('下图展示主分支上连续的开发与合并历史，可以清晰看到 C3 后端集成、D3 回归测试与文档补充以及各次 PR 合并的时间顺序。')
figure('commits.png', 'main 分支 Commit 提交与合并历史截图', ('来源：GitHub Commit 历史，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/commits/main/'), width=CONTENT_W, max_height=5.1)
para('在 12 月 10 日至 20 日的核心三轮迭代中（截至基线 f108c92，共 53 条可达提交，排除 9 条合并提交后为 44 条非 merge 提交），四位成员的提交次数与文本增删行统计如下表；12 月 21 日 A 进一步在主分支补充了逐步编译网页实验台（反映在上方 Contributors 统计的 9 次提交与新增行数中）。')
table(['成员', '姓名', 'GitHub 账号', '核心三轮非 merge 提交', '核心三轮增加行', '核心三轮删除行'], [
    ['A', '周禹佟', 'revival-of-hope', '8', '+1,369', '-113'],
    ['B', '徐亦尘', 'Crayon327', '3', '+925', '-44'],
    ['C', '刘夏', 'Catherine-Liu2004', '22', '+852', '-84'],
    ['D', '付林轩', 'mizusawa-matsuri937', '11', '+1,427', '-78'],
], [0.55, 0.85, 1.75, 1.38, 1.0, 1.0])

heading('关键 Pull Request 证据：B3、C3 与 D3', 2)
para('团队采用 Fork + Pull Request 流程完成跨成员合并，共完成 PR #1（B1）至 PR #9（D3）九次合并。以下选取第三轮最具代表性的三个关键里程碑作为过程佐证：B3 交付完整前端生成器，C3 接通完整编译与执行链，D3 完成全量集成回归与文档定稿。')

para('（1）B3（PR #7）：由徐亦尘（Crayon327）从 B3 分支发起，合入 1 条提交（f705786），改动 10 个文件（+683 / -15），交付 ccgen 主入口、独立 parser 模板、mini-C 规则与离线 HTML 构造报告。组长于 2026 年 12 月 20 日 11:48 留言确认前端生成器完整可用，提交正式 Approved 评审并合并为 7cae72d。[6]')
figure('B3-overview.png', 'B3 PR #7 概览：分支、改动统计与完整前端生成器交付说明', ('来源：B3 PR #7，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/7'), width=CONTENT_W, max_height=3.55)
figure('B3-merge.png', 'B3 PR #7 审核与合并记录：组长确认、Approved 批准与合并提交 7cae72d', ('来源：B3 PR #7 时间线，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/7#pullrequestreview-6428103832'), width=CONTENT_W, max_height=2.55)

para('（2）C3（PR #8）：由刘夏（Catherine-Liu2004）从 feature/c3 分支发起，包含 13 条细分提交，改动 12 个文件（+605 / -20），完成编译器驱动、前端加载、错误诊断、clang 后端集成、完整演示程序 demo.mc 以及配套测试。组长于 12 月 20 日 16:40 留言确认基本编译器可用于演示，并合并为 5085609。[7]')
figure('C3-overview.png', 'C3 PR #8 概览：13 条提交接通从源码到可执行程序的完整编译链', ('来源：C3 PR #8，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/8'), width=CONTENT_W, max_height=3.55)
figure('C3-merge.png', 'C3 PR #8 确认与合并记录：合并提交 5085609', ('来源：C3 PR #8 时间线，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/8#issuecomment-7883532829'), width=CONTENT_W, max_height=2.45)

para('（3）D3（PR #9）：由付林轩（mizusawa-matsuri937）从 D3 分支发起，包含 5 条提交，改动 16 个文件（+1,146 / -36），补充深层 AST、BOM/CRLF 处理、路径冲突保护、独立运行等集成回归测试，并提交验证日志与初始程序设计文档。组长于 12 月 20 日 22:59 确认测试与账号信息齐全后合并为 38d566b。[8]')
figure('D3-overview.png', 'D3 PR #9 概览：全量集成测试、回归用例与文档交付', ('来源：D3 PR #9，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/9'), width=CONTENT_W, max_height=3.55)
figure('D3-merge.png', 'D3 PR #9 确认与合并记录：合并提交 38d566b', ('来源：D3 PR #9 时间线，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/9#issuecomment-7888915254'), width=CONTENT_W, max_height=2.45)

# 6 参考资料与文件索引
heading('参考资料与文件索引')
refs = [
    ('[1] 课程任务书，《编译原理-期末项目(2026)》，第 1–6 页。', None),
    ('[2] 项目 GitHub 仓库：revival-of-hope/minic-compiler', 'https://github.com/revival-of-hope/minic-compiler'),
    ('[3] LLVM Kaleidoscope 教程第 3 章：AST 到 LLVM IR 代码生成', 'https://releases.llvm.org/8.0.1/docs/tutorial/LangImpl03.html'),
    ('[4] Docker 官方文档：Compose Application Model', 'https://docs.docker.com/compose/intro/compose-application-model/'),
    ('[5] GitHub Commit 历史：main 分支提交记录', 'https://github.com/revival-of-hope/minic-compiler/commits/main/'),
    ('[6] GitHub Pull Request #7：B3 语法分析器生成与构造报告', 'https://github.com/revival-of-hope/minic-compiler/pull/7'),
    ('[7] GitHub Pull Request #8：C3 编译器驱动与 clang 后端集成', 'https://github.com/revival-of-hope/minic-compiler/pull/8'),
    ('[8] GitHub Pull Request #9：D3 全量集成测试与程序设计文档', 'https://github.com/revival-of-hope/minic-compiler/pull/9'),
    ('[9] Python 3.13 官方文档：subprocess 子进程管理', 'https://docs.python.org/3.13/library/subprocess.html'),
]
for label, url in refs:
    p = para('')
    p.paragraph_format.space_after = Pt(3)
    if url:
        link(p, label, url)
    else:
        p.add_run(label)

table(['仓库路径', '说明'], [
    ['rules/、ccgen/', 'mini-C 词法与语法规则、自动机及规范 LR(1) 生成器源码'],
    ['minic/、web/', '语义检查、LLVM IR 生成、后端驱动、AST 可视化与网页实验台'],
    ['examples/demo.mc', '覆盖变量声明、赋值、分支、循环与输入输出的综合演示程序'],
    ['tests/', '91 项自动化单元测试与集成回归用例'],
    ['Dockerfile、compose.yaml', 'Python 3.13.7 + clang-16 统一容器配置'],
    ['doc/team/协作顺序.md、A.md—D.md', '三轮协作顺序、成员分工与模块接口交接文档'],
    ['doc/task1/evidence/step-tests.log', '91 项全量回归实测原始日志'],
    ['doc/task2/evidence/', '本报告引用的网页、Contributors、Commit 与 PR 原始截图'],
], [2.75, 3.78])

# 7 GenAI 使用情况说明
heading('GenAI 使用情况说明')
para('本项目在开发与收尾过程中合理使用大语言模型编程助手作为辅助工具，主要使用的工具包括 OpenAI Codex 与 Claude。团队明确划定了辅助边界：所有核心编译算法的设计思路、课程规则对照、模块接口联调以及最终实测验收均由团队成员理解、审核并实际运行确认；AI 工具主要用于工程提效、边界测试补充和文档排版整理。')
table(['使用阶段', '主要工具', '具体辅助内容', '团队审核与确认方式'], [
    ['前端交互与容器配置', 'OpenAI Codex', '编写网页实验台 HTML/CSS/JS、标准库 API 及 Docker 入口调试', '在 Docker 与 Chrome 实测四步运行、错误停止与产物导出'],
    ['边界检查与测试补充', 'OpenAI Codex / Claude', '排查路径冲突、深层嵌套与 BOM 边界，补充回归测试用例', '逐条审查测试断言，实测 91 项回归全部通过'],
    ['文档与演示材料整理', 'OpenAI Codex / Claude', '整理文档结构、核对截图证据、辅助生成 Word 排版与演示稿', '对照源码、原始测试日志与 GitHub 真实记录逐项核验'],
], [1.3, 1.3, 2.05, 1.88])

doc.core_properties.title = 'mini-C 编译器生成器与编译器程序设计文档'
doc.core_properties.subject = '编译原理期末项目（2026），第四组'
doc.core_properties.author = '第四组（周禹佟、徐亦尘、刘夏、付林轩）'
doc.core_properties.keywords = 'mini-C, Thompson, DFA, LR(1), LLVM IR, 编译器生成器'

upd = OxmlElement('w:updateFields')
upd.set(qn('w:val'), 'true')
doc.settings.element.append(upd)

doc.save(OUTPUT)
(EVIDENCE / 'figures.json').write_text(json.dumps(figures, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Saved {OUTPUT} ({OUTPUT.stat().st_size} bytes); figures={fig_idx}, tables={len(doc.tables)}')
