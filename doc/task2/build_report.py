from pathlib import Path
import json
from PIL import Image
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / 'doc/task2/evidence'
OUTPUT = ROOT / 'doc/Program_Design.docx'
doc = Document()
section = doc.sections[0]
section.page_width, section.page_height = Inches(8.5), Inches(11)
section.top_margin = section.bottom_margin = Inches(.85)
section.left_margin = section.right_margin = Inches(.9)
section.header_distance = section.footer_distance = Inches(.35)
section.different_first_page_header_footer = True
WIDTH = 6.7


def font(style, size, east='宋体', bold=False):
    style.font.name = 'Times New Roman'
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0, 0, 0)
    fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    fonts.set(qn('w:eastAsia'), east)
    for key in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme'):
        fonts.attrib.pop(qn('w:' + key), None)


for name, size in [('Normal', 12), ('Title', 20), ('Subtitle', 14), ('Heading 1', 15), ('Heading 2', 13), ('Caption', 10)]:
    font(doc.styles[name], size, bold=name in ('Title', 'Heading 1', 'Heading 2'))
normal = doc.styles['Normal'].paragraph_format
normal.line_spacing = 1.15
normal.space_before, normal.space_after = Pt(0), Pt(6)
normal.widow_control = True
for name in ('Heading 1', 'Heading 2'):
    pf = doc.styles[name].paragraph_format
    pf.space_before, pf.space_after = Pt(12), Pt(6)
    pf.keep_with_next = True
    pf.keep_together = True
    pf.page_break_before = False
doc.styles['Caption'].paragraph_format.space_before = Pt(4)
doc.styles['Caption'].paragraph_format.space_after = Pt(5)
for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr'):
    border.getparent().remove(border)


def field(paragraph, instruction, cached=''):
    for typ in ('begin', 'separate', 'end'):
        run = OxmlElement('w:r')
        char = OxmlElement('w:fldChar')
        char.set(qn('w:fldCharType'), typ)
        run.append(char)
        paragraph._p.append(run)
        if typ == 'begin':
            run = OxmlElement('w:r')
            value = OxmlElement('w:instrText')
            value.set(qn('xml:space'), 'preserve')
            value.text = ' ' + instruction + ' '
            run.append(value)
            paragraph._p.append(run)
        elif typ == 'separate' and cached:
            paragraph.add_run(cached)


numbering = doc.part.numbering_part.element
abstract = OxmlElement('w:abstractNum')
abstract.set(qn('w:abstractNumId'), '50')
for level in (0, 1):
    item = OxmlElement('w:lvl'); item.set(qn('w:ilvl'), str(level))
    for name, val in [('start', '1'), ('numFmt', 'decimal'), ('lvlText', '%1' if level == 0 else '%1.%2'), ('lvlJc', 'left')]:
        node = OxmlElement('w:' + name); node.set(qn('w:val'), val); item.append(node)
    props = OxmlElement('w:pPr')
    tab = OxmlElement('w:tabs'); stop = OxmlElement('w:tab')
    stop.set(qn('w:val'), 'num'); stop.set(qn('w:pos'), '500' if level else '380')
    tab.append(stop); props.append(tab)
    indent = OxmlElement('w:ind'); indent.set(qn('w:left'), '500' if level else '380'); indent.set(qn('w:hanging'), '500' if level else '380')
    props.append(indent); item.append(props); abstract.append(item)
numbering.append(abstract)
num = OxmlElement('w:num'); num.set(qn('w:numId'), '50')
ref = OxmlElement('w:abstractNumId'); ref.set(qn('w:val'), '50'); num.append(ref); numbering.append(num)


def heading(text, level=1):
    p = doc.add_heading(text, level)
    props = p._p.get_or_add_pPr()
    numpr = OxmlElement('w:numPr')
    ilvl = OxmlElement('w:ilvl'); ilvl.set(qn('w:val'), str(level - 1))
    identifier = OxmlElement('w:numId'); identifier.set(qn('w:val'), '50')
    numpr.append(ilvl); numpr.append(identifier); props.append(numpr)
    return p


def para(text, style=None):
    return doc.add_paragraph(text, style)


def link(p, label, url):
    rel = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), rel)
    run = OxmlElement('w:r'); props = OxmlElement('w:rPr')
    color = OxmlElement('w:color'); color.set(qn('w:val'), '215F8B'); props.append(color)
    underline = OxmlElement('w:u'); underline.set(qn('w:val'), 'single'); props.append(underline)
    run.append(props); value = OxmlElement('w:t'); value.text = label; run.append(value); h.append(run); p._p.append(h)


def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for column, width in zip(t.columns, widths):
        column.width = Inches(width)
    for i, name in enumerate(headers):
        t.rows[0].cells[i].text = name
    header = t.rows[0]._tr.get_or_add_trPr()
    repeat = OxmlElement('w:tblHeader'); header.append(repeat)
    for values in rows:
        cells = t.add_row().cells
        for cell, value in zip(cells, values): cell.text = str(value)
    for ridx, row in enumerate(t.rows):
        for cidx, cell in enumerate(row.cells):
            cell.width = Inches(widths[cidx])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            tcpr = cell._tc.get_or_add_tcPr()
            borders = OxmlElement('w:tcBorders')
            for edge in ('top', 'left', 'bottom', 'right'):
                border = OxmlElement('w:' + edge)
                for key, value in [('val', 'single'), ('sz', '4'), ('color', 'D9D9D9')]: border.set(qn('w:' + key), value)
                borders.append(border)
            tcpr.append(borders)
            margins = OxmlElement('w:tcMar')
            for edge in ('top', 'left', 'bottom', 'right'):
                margin = OxmlElement('w:' + edge); margin.set(qn('w:w'), '80'); margin.set(qn('w:type'), 'dxa'); margins.append(margin)
            tcpr.append(margins)
            if ridx == 0:
                shade = OxmlElement('w:shd'); shade.set(qn('w:fill'), 'EFEFEF'); tcpr.append(shade)
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.05
                p.paragraph_format.keep_with_next = ridx == 0
                for run in p.runs:
                    run.font.size = Pt(10.5); run.bold = ridx == 0
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def code(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.keep_together = True
    run = p.add_run(text)
    run.font.name = 'Consolas'; run.font.size = Pt(9.5)
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), '宋体')
    shade = OxmlElement('w:shd'); shade.set(qn('w:fill'), 'F5F5F5'); p._p.get_or_add_pPr().append(shade)
    return p


figure_number = 0
figures = []


def figure(filename, title, source=None, width=WIDTH, max_height=5.5):
    global figure_number
    figure_number += 1
    image = EVIDENCE / filename
    w, h = Image.open(image).size
    width = min(width, max_height * w / h)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1
    p.paragraph_format.keep_with_next = True
    shape = p.add_run().add_picture(str(image), width=Inches(width))
    shape._inline.docPr.set('descr', title + '，2026年12月21日实际截图')
    cap = doc.add_paragraph(style='Caption')
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.add_run('图 '); field(cap, 'SEQ Figure \\* ARABIC', str(figure_number)); cap.add_run('  ' + title)
    cap.paragraph_format.keep_with_next = bool(source)
    if source:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(7)
        sp.paragraph_format.line_spacing = 1
        sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        sp.style = doc.styles['Caption']
        link(sp, source[0], source[1])
    figures.append(dict(number=figure_number, file=filename, title=title, width=width))


hp = section.header.paragraphs[0]
hp.text = 'mini-C 编译器生成器与编译器    程序设计文档'
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
for r in hp.runs: r.font.size = Pt(9)
fp = section.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.add_run('第 '); field(fp, 'PAGE', '1'); fp.add_run(' 页')
for r in fp.runs: r.font.size = Pt(9)

for text, style in [('编译原理期末项目', 'Subtitle'), ('mini-C 编译器生成器与编译器', 'Title'), ('程序设计文档', 'Title')]:
    p = para(text, style); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
p = para('第四组    周五1-2节\n版本 2.0    2026年12月21日')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(15)
table(['成员', '姓名', '学号', '主要职责'], [
    ['A（组长）', '周禹佟', '2453727', '词法算法、生成器、项目整合'],
    ['B', '徐亦尘', '2453745', '文法、规范LR(1)、语法生成'],
    ['C', '刘夏', '2250679', '语义检查、LLVM IR、驱动与后端'],
    ['D', '付林轩', '2453726', 'AST可视化、Docker、测试与文档']
], [.85, .95, .95, 3.95])
p = para('摘要'); p.runs[0].bold = True
para('本项目完成从词法、语法规则到独立分析器的生成，再使用生成的分析器将mini-C源程序转换为Token、抽象语法树和LLVM IR。词法生成采用Thompson构造、子集法和等价状态划分；语法生成采用规范LR(1)。clang负责后续优化、汇编和链接，Docker统一运行环境。')
para('网页将编译拆为词法分析、语法分析、IR生成、编译运行四步，点击一次只推进一个阶段，并可保存中间产物。2026年12月21日的完整回归共91项，全部通过。本文结合源码、运行截图，以及B3、C3、D3的PR与Commit记录说明设计、实现、测试和团队协作。')
p = para('关键词：编译器生成器；有限自动机；规范LR(1)；LLVM IR；逐步编译')
for r in p.runs: r.font.size = Pt(10.5)
p = doc.add_paragraph(); link(p, '项目仓库：https://github.com/revival-of-hope/minic-compiler', 'https://github.com/revival-of-hope/minic-compiler')
doc.add_page_break()

p = para('目录', 'Title'); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = para(''); field(p, 'TOC \\o "1-1" \\h \\z \\u', '目录由Word更新')
doc.add_page_break()

heading('需求分析')
para('课程要求实现词法分析器生成器和语法分析器生成器：输入语言规则，输出相应分析器；再将源程序转换为单词内部表达、可视化AST和中间代码。优化与机器码生成为可选项。本项目选择规范LR(1)和LLVM IR路线，演示程序覆盖声明、赋值、分支、循环、输入输出。[1]')
table(['需求', '实现位置', '可观察结果'], [
    ['词法生成', 'ccgen/regex.py、nfa.py、dfa.py、lexspec.py', '正规式构造NFA、DFA、最小DFA与lexer'],
    ['语法生成', 'ccgen/grammar.py、lr1.py、parser_template.py', '规范LR(1)分析表与独立parser'],
    ['中间产物', 'minic/astviz.py、irgen.py', 'Token、可视化AST、LLVM IR'],
    ['后端运行', 'minic/backend.py', '优化IR、汇编、可执行程序及输出'],
    ['课堂演示', 'minic/web.py、web/', '四阶段逐次执行和产物导出']
], [1.05, 2.85, 2.8])
para('语言范围按课程附录的37条原始产生式实现：仅有int变量、代码块、if/else、while、read/write、四则运算和六种关系运算，支持//注释。表达式的乘除高于加减，同级左结合；关系表达式不接受连续比较，else与最近未匹配的if配对。')

heading('总体方案与模块接口')
para('系统把规则生成与程序编译分为两层。ccgen处理语言规则，生成lexer.py、parser.py、两份JSON分析表和report.html；生成的分析器仅依赖Python标准库。minic使用这些分析器产生Token与AST，再完成mini-C专用的语义检查和IR翻译。网页复用同一套模块，按阶段调用，后端仍由clang完成。[2]')
code('词法规则 + 语法规则 → ccgen → lexer.py / parser.py\n源程序 → Token → AST → 语义检查 → LLVM IR\nLLVM IR → clang → 优化IR / 汇编 / 可执行程序')
table(['组件', '输入 → 输出', '职责'], [
    ['ccgen', '规则文本 → 分析表与独立分析器', '构造自动机、LR(1)表和生成源码'],
    ['lexer / parser', '源码 → Token → AST', '按生成表识别具体语言'],
    ['semantic / irgen', 'AST → 诊断、绑定 → IR', '作用域、整数检查和控制流翻译'],
    ['backend', 'IR → 优化IR、汇编、程序', '调用clang并传播执行结果'],
    ['web', '一次点击 → 一个阶段的结果', '保存阶段状态和前序产物，展示与导出']
], [1.25, 2.4, 3.05])
para('生成器中没有写死mini-C的记号或产生式，语言定义位于rules/minic.lex和rules/minic.grammar。测试使用计算器规则生成另一套分析器，核对生成器的通用性。各层通过Token和AST字段衔接，语义与IR模块共同使用绑定后的变量存储名。')

heading('词法分析器生成')
heading('正规式解析与Thompson构造', 2)
para('RegexParser将正规式解析为字符集合、连接、选择与重复等结构。NFA.fragment为每个子结构创建入口和出口：字符集合用带字符的边相连；连接把前一片段出口经ε边接到后一片段入口；选择建立分叉与合流；星号增加跳过片段和返回入口的ε边。ε边不消耗输入。')
para('多条词法规则合并到同一个NFA初态，接受状态记录规则编号。closure沿ε边求闭包，move先读取一个字符，再扩展闭包。规则优先级随接受状态保留，因此后续转换为DFA时仍能区分同长度匹配。可接受空串的Token规则在生成阶段拒绝，避免扫描器停留在原位置。')
heading('子集法与DFA最小化', 2)
para('子集法把NFA状态集合视为一个DFA状态，初态为NFA初态的ε闭包。对每个字符求move及闭包；新集合分配新编号并继续扩展，已有集合复用编号。一个集合包含多个接受规则时，取最靠前的规则。')
para('最小化先按接受记号划分状态，再根据每个字符转移到的目标分组反复细分，直到分组稳定。不同接受记号的状态不会合并。商自动机通过BFS重新编号，保证同一规则的生成结果稳定。当前词法表为部分转移表，缺失边表示本次匹配结束。')
para('字符域采用ASCII 0–127及OTHER类，取反字符类可覆盖中文注释等其他字符。当前规则共27项，其中WS和COMMENT两项跳过，实际输出Token类别25种；构造得到177个NFA状态、48个DFA状态，最小化后44个状态。')
heading('最长匹配、属性与位置', 2)
para('扫描器从当前位置沿DFA前进，持续记录最近的接受位置；无可用转移时，返回最后一个接受点，实现最长匹配。同长度匹配按规则顺序选择，因此int识别为关键字，integer仍整体识别为标识符，>=也不会拆成两个记号。')
para('Token保存code、kind、attr、lexeme、line、col。固定串记号的attr为null，标识符和数字保留词素。空白与注释不输出。非法字符产生L001及行列，跳过该字符后继续收集词法错误。文件开头允许忽略一个UTF-8 BOM。')

heading('规范LR(1)语法分析器生成')
heading('文法与AST构造动作', 2)
para('read_grammar逐行读取上下文无关文法，保存产生式编号、左部、右部及构造动作。空串用ε或%empty表示。课程原始规则37条，增加S\'→S后为38条。动作中的$1表示右部第一个语义值，Node(field=$1)构造节点，[$1,*$2]构造语句列表；动作先解析为数据，再由运行时解释。')
code('Program → StatementList             ⇒ Program(body=$1)\nVarDecl → int IDENT = Expr ;        ⇒ VarDecl(name=$2, init=$4)\nAddExpr → AddExpr + Term            ⇒ BinaryOp(op=$2, left=$1, right=$3)')
heading('FIRST、闭包和状态族', 2)
para('FIRST与nullable通过不动点迭代计算。LR(1)项目用“产生式编号、点位置、向前看符号”表示。若项目的点后是非终结符B，则把B的每条产生式加入闭包；新项目的向前看取FIRST(βa)，其中β为B之后的符号串，a为原向前看符号。')
para('GOTO把点越过某个符号后再求闭包。实现以完整项目集合去重，保留各项目的向前看信息，不按LR(0)核合并为LALR。初态为closure({[S\'→·S,$]})，不断拓展得到当前mini-C规则的264个规范LR(1)状态。')
heading('分析表、冲突与运行时', 2)
para('终结符转移形成ACTION中的shift，完整项目按向前看形成reduce，增广产生式完成且读到$时accept；非终结符转移写入GOTO。无法按声明消解的冲突会报告状态和项目。mini-C仅显式声明else遇移进/归约冲突时取移进，当前记录2处这类冲突。')
para('生成parser使用状态栈、语义值栈和位置栈。移进压入Token；归约弹出右部对应的值，执行构造动作，再通过GOTO压入左部状态。出错时报告实际记号、期望集合及位置，停止产生AST。对1+2*3，AST的根运算为+，其右子树为*；对8/4/2，则形成(8/4)/2。')

heading('语义检查与LLVM IR')
heading('AST与作用域', 2)
para('AST使用嵌套字典和列表，节点保留type、line、col及语义字段。Program.body是语句列表，VarDecl.name/init描述声明，BinaryOp.op/left/right描述二元运算。astviz通过迭代遍历输出文本树、DOT和离线HTML/SVG，网页另提供缩放、适应画布及点击定位。')
para('语义检查维护作用域栈：变量使用从内向外查找，重复声明只检查当前层。初始化表达式先检查，再登记新声明；内层可遮蔽外层变量。变量绑定到唯一_slot存储名，使不同作用域的同名变量不会共用地址。')
table(['代码', '触发条件', '处理'], [
    ['S001', '使用未声明变量', '给出使用位置，不生成IR'],
    ['S002', '当前作用域重复声明', '给出声明位置，不生成IR'],
    ['S003', '字面量超过2147483647', '按归一化长度与字典序判定']
], [.7, 2.1, 3.9])
heading('表达式与变量', 2)
para('IR生成器为临时结果分配%t1等寄存器名；数字直接生成i32常量，变量通过load读取，声明和赋值通过store写入。加减乘除分别映射为add、sub、mul、sdiv。比较使用有符号icmp，结果i1经zext转换为i32的0或1。')
code('int x = 1 + 2 * 3;\nwrite(x);\n\n%t1 = mul i32 2, 3\n%t2 = add i32 1, %t1\nstore i32 %t2, ptr %x.addr\n; 读取x后调用printf，输出7')
para('变量地址的alloca统一放入main的entry块，初始化和赋值仍保持源程序顺序。未初始化变量置零。临时结果使用SSA形式，变量赋值通过内存表达，后续优化交给clang。项目直接生成文本LLVM IR，不依赖LLVM的Python绑定；课程教程用于理解AST到IR的转换思路。[3]')
heading('分支、循环与输入输出', 2)
para('条件把i32表达式与0比较，非零为真。if生成then、可选else与end块；while生成cond、body和end块，循环体末尾跳回cond。read/write分别调用scanf/printf，格式字符串在IR模块中定义。')
para('整数按i32处理，加减乘溢出回绕；除法向零截断。当前语言不包含函数、数组、逻辑运算或一元负号，语法诊断只报告首个错误；运行时除零、INT_MIN/-1及非法read输入未作专门检查。')

heading('编译器驱动与运行环境')
heading('驱动和后端', 2)
para('命令行驱动依次保存Token、AST和IR，--stop-after tokens/ast/ir可在相应阶段结束。后端生成优化IR、汇编和可执行程序；--run转交标准输入输出。诊断和构建信息写stderr，源程序结果写stdout。')
para('驱动和生成器先检查输入输出的重名、路径别名及目录冲突，再开始写入。符号链接通过resolve比较，已有硬链接通过samefile识别。后端文件名与tokens.json等固定产物冲突时追加.program。clang不可用或失败时，保留已完成的前端与IR产物。')
table(['退出码', '含义', '示例'], [
    ['0', '成功', '正常生成、编译或执行'],
    ['1', '源程序错误', '非法字符、语法不匹配、未声明变量'],
    ['2', '规则、用法或路径错误', '错误文法、未消解冲突、输入输出重名'],
    ['3', '后端错误', 'clang缺失或构建失败']
], [.75, 1.8, 4.15])
heading('Docker与使用入口', 2)
para('项目以Python 3.13.7 slim-bookworm为基础安装clang-16及系统链接依赖，使用非root用户。Compose统一描述服务、挂载和端口，源码只读挂载到/workspace。compiler服务禁网，CLI产物写/artifacts并映射宿主out；web服务只向宿主127.0.0.1:8080发布端口。[4]')
code('docker compose build\ndocker compose run --rm -T compiler test\n\n# PowerShell演示\n\'5\' | docker compose run --rm -T compiler demo\n\n# 启动网页\ndocker compose up -d --build web')
para('网页地址为http://127.0.0.1:8080。普通HTML/CSS/JS修改后刷新即可，Python服务代码变化后重启web。Docker生成Linux可执行文件，仍在容器内运行。宿主需要可用的Docker Linux引擎，第一次构建需要联网。')

heading('网页逐步运行与演示结果')
heading('四阶段会话', 2)
para('网页将编译过程拆为四次点击。首次请求提交源码、stdin和优化级别，后续请求只携带会话ID。服务保存Token、AST、IR及当前阶段，下一步直接使用前序产物。前三步不调用clang；第四步才构建并执行程序。')
table(['点击', '本次工作', '新增产物'], [
    ['1', '词法分析', 'tokens.txt、tokens.json'],
    ['2', '使用已有Token做语法分析', 'ast.json、ast.txt、ast.html、ast.dot'],
    ['3', '语义检查和IR生成', 'source.ll'],
    ['4', '优化、汇编、链接并执行', '优化IR、汇编、程序输出']
], [.6, 2.5, 3.6])
para('当前阶段图标可点击继续，运行中旋转，完成后变为对勾；已完成阶段可回看。修改源码、输入或优化级别会回到词法阶段，旧请求返回时不会覆盖新输入。导出ZIP仅包含截至当前阶段的产物。')
figure('flow.png', '词法与语法完成后，下一阶段等待生成IR', width=WIDTH, max_height=1)
heading('Token与语法树', 2)
para('表达式样例为int x=1+2*3; write(x);。第一次点击后只出现Token，表中可查看种别、原文、属性与行列，并按记号或词素筛选。此时没有AST、IR或运行结果。')
figure('result-tokens.png', '第一次点击后的Token表', ('来源：本地编译实验台，2026-12-21', 'http://127.0.0.1:8080'), width=6.1, max_height=5.5)
para('第二次点击使用已有Token生成AST。图中+的右子树为*，对应先乘后加；节点保留源码位置，点击可以定位编辑器。适应画布同时考虑宽高，放大后可以滚动查看细节。')
figure('result-ast.png', '第二次点击后的表达式AST', ('来源：本地编译实验台，2026-12-21', 'http://127.0.0.1:8080'), width=6.1, max_height=4.9)
heading('IR与机器程序执行', 2)
para('第三次点击先检查作用域和整数范围，再从AST生成LLVM IR。原始IR可直接查看或复制；优化IR和汇编在完成第四步后开放。')
figure('result-ir.png', '第三次点击生成的LLVM IR', ('来源：本地编译实验台，2026-12-21', 'http://127.0.0.1:8080'), width=6.1, max_height=5.4)
para('完整演示程序声明n、i、sum、fact，通过read读取n，在while中求1到n的和与阶乘，最后用if/else输出奇偶。输入5，第四次点击后的stdout为15、120、1。分别选择-O0与-O2，实测输出一致。')
figure('result-output.png', '完整演示输入5后的执行结果', ('来源：本地编译实验台，2026-12-21', 'http://127.0.0.1:8080'), width=6.1, max_height=3.8)
heading('分析器生成', 2)
para('生成页保留词法/语法规则切换、生成按钮、报告入口和两个分析器下载。报告包含正规式、最小DFA转换表、编号产生式、FIRST、ACTION/GOTO和冲突消解；规则说明和统计集中在报告中，主界面保持简洁。')
figure('web-generator.png', '简化后的分析器生成界面', ('来源：本地编译实验台，2026-12-21', 'http://127.0.0.1:8080'), width=WIDTH, max_height=4.4)

heading('系统测试与结果分析')
heading('验证环境与结果', 2)
para('测试由Python标准库unittest执行，生成物写入独立临时目录。最近一次完整回归于2026年12月21日在Docker Linux环境完成：Python 3.13.7、Debian clang 16.0.6，共91项，0失败、0错误、0跳过，耗时49.844秒，退出码0。原始日志为doc/task1/evidence/step-tests.log。')
table(['验证层次', '内容', '实际结果'], [
    ['历史D3集成', '2026-12-20，原编译链与回归', '77项；历史记录见D3 PR与旧报告'],
    ['当前全量回归', '原77项 + 14项网页测试', '91项全部通过，49.844秒'],
    ['浏览器交互', 'Chrome 159.0.8154.108，1440×1120与390×844', '四阶段、导出、错误、键盘和布局通过'],
    ['运行一致性', '完整demo，输入5，-O0/-O2', '均为15、120、1，退出0'],
    ['规则对照', '课程附录与仓库文法逐条比较', '原始37条一致，0差异']
], [1.2, 3.0, 2.5])
heading('案例与判据', 2)
table(['类别', '输入或操作', '观察与判据'], [
    ['自动机等价', '(a|b)*abb及边界字符串', 'NFA、DFA、最小DFA接受结果一致'],
    ['词法', 'int、integer、>=、中文注释', '关键字/标识符区分、最长匹配、注释跳过'],
    ['语法', '1+2*3、8/4/2、嵌套if', '优先级、左结合、最近if配else'],
    ['规则错误', '未声明冲突、越界构造动作', '生成失败并给出规则位置'],
    ['源程序错误', '@；缺少分号；write(missing);', '分别在词法、语法、IR阶段停止并定位'],
    ['作用域与运行', '内层同名、算术、循环、I/O、回绕', '作用域隔离，-O0/-O2结果一致'],
    ['逐步边界', '连续四次点击并监测函数调用', 'lexer/parser/IR各一次，第四步才构建和执行'],
    ['产物隔离', '中途导出、编辑后重新运行', 'Token ZIP为5文件、IR ZIP为10文件；无旧结果混入'],
    ['独立与稳定', '脱离仓库运行，两次生成', '仅依赖标准库，同输入生成内容一致'],
    ['路径与恢复', '输入输出别名、超时及大量输出', '保留输入，停止本次操作后可重新运行']
], [1.1, 2.35, 3.25])
para('网页后端测试通过调用计数确认阶段边界：第一次只调用lexer，第二次新增一次parser，第三次新增一次IR生成，前三次均未启动后端子进程。浏览器还验证了运行中、完成和错误图标，修改时丢弃旧响应，以及生成/报告/下载流程。截图于同日重新采集，完整91项结果沿用上列实测日志。')

heading('团队协作与过程管理')
heading('协作顺序与职责文档', 2)
para('项目未使用Issues，以doc/team/协作顺序.md和A.md、B.md、C.md、D.md记录任务顺序、负责人、接口和交接条件。三轮按A/B/C/D交替推进，前一阶段合入后再同步共享主线；B3提供完整生成器，C3接通完整编译链，D3组织集成测试与正式文档。目录截图为用户提供的原始分工材料。')
figure('team-directory.png', 'team目录中的协作顺序与四人分工文档', width=1.8, max_height=1.6)
table(['成员与账号', '三轮主要任务', '交接成果'], [
    ['A 周禹佟\nrevival-of-hope', '正则/NFA；DFA与最小化；独立lexer与整合', '词法表、Token与统一入口'],
    ['B 徐亦尘\nCrayon327', '文法/动作；LR(1)表；独立parser与报告', 'Token到AST的接口与前端生成物'],
    ['C 刘夏\nCatherine-Liu2004', '语义；IR；驱动/clang后端', '诊断、LLVM IR、可运行程序'],
    ['D 付林轩\nmizusawa-matsuri937', 'AST可视化；Docker入口；集成与文档', '展示产物、测试日志与报告']
], [1.75, 2.8, 2.15])
para('协作顺序表规定阶段依赖，A—D文档说明函数、输入输出及检查方法，PR记录该阶段交付和合并，Commit记录具体变更。本文选B3、C3、D3作为关键实例，依次对应完整前端、完整编译链与集成验收。')
heading('Commit记录与贡献分布', 2)
para('GitHub的main历史可见D3文档补充、回归测试和合并记录，以及C3的后端集成提交。图中38d566b为D3合并提交，5085609为C3合并提交。它们把测试、文档、功能整合及最终主线衔接起来。[5]')
figure('commits.png', 'main分支的D3、C3提交与合并历史', ('来源：GitHub Commit历史，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/commits/main/'), width=WIDTH, max_height=6)
para('截至基线f108c92，main可达历史共53条提交，排除9条merge后为44条。下表按本地git log累计统计文本增删行；二进制不计入行数。Git作者别名Crayon、Raven分别与B、C的PR账号交叉对应。')
table(['成员', 'Git作者', '非merge提交', '增加行', '删除行'], [
    ['A', 'revival-of-hope', '8', '1369', '113'],
    ['B', 'Crayon', '3', '925', '44'],
    ['C', 'Raven', '22', '852', '84'],
    ['D', 'mizusawa-matsuri937', '11', '1427', '78']
], [.55, 2.45, 1.3, 1.2, 1.2])
para('提交时间覆盖12月10日至20日：A承担初始化及整合，B在16日至18日提交语法阶段，C与D在17日至20日推进编译链、测试和文档。增删量包含修改与重写，用于说明活动分布；各阶段的实际内容以下面的PR为准。')
heading('B3：完整前端与构造报告', 2)
para('B3由Crayon327从B3分支提交PR #7，增加完整生成入口、独立parser、规则和构造报告。该PR包含1条提交f705786，变更10个文件，增加683行、删除15行。2026年12月20日11:48（UTC+8），组长确认阶段完成，随后给出APPROVED并合并为7cae72d。[6]')
figure('B3-overview.png', 'B3 PR #7的目标、分支与生成器交付', ('来源：B3 PR #7，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/7'), width=WIDTH, max_height=3.65)
figure('B3-merge.png', 'B3的完成确认、正式批准与合并', ('来源：B3 PR #7时间线，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/7#pullrequestreview-6428103832'), width=WIDTH, max_height=2.8)
heading('C3：驱动、后端与完整编译链', 2)
para('C3由Catherine-Liu2004从feature/c3分支提交PR #8，连接前端加载、语义与IR、clang后端，补充完整demo和测试。该PR含13条提交、12个变更文件，增加605行、删除20行。组长在2026年12月20日16:40（UTC+8）确认编译器可用于演示，并合并为5085609。[7]')
figure('C3-overview.png', 'C3 PR #8的完整编译链交付', ('来源：C3 PR #8，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/8'), width=WIDTH, max_height=3.65)
figure('C3-merge.png', 'C3的阶段确认与合并', ('来源：C3 PR #8时间线，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/8#issuecomment-7883532829'), width=WIDTH, max_height=2.7)
heading('D3：集成测试与程序设计文档', 2)
para('D3由mizusawa-matsuri937提交PR #9，补充AST、独立运行、路径与深层输入回归，并提交当时77项测试记录及程序设计文档。该PR含5条提交、16个变更文件，增加1146行、删除36行。组长于2026年12月20日22:59（UTC+8）确认测试和账号信息完成，合并为38d566b。[8]')
figure('D3-overview.png', 'D3 PR #9的集成测试与文档交付', ('来源：D3 PR #9，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/9'), width=WIDTH, max_height=3.65)
figure('D3-merge.png', 'D3的收尾确认与合并', ('来源：D3 PR #9时间线，2026-12-21', 'https://github.com/revival-of-hope/minic-compiler/pull/9#issuecomment-7888915254'), width=WIDTH, max_height=2.7)
para('三条记录形成“前端可用—完整编译链—集成测试与文档”的交接顺序。B3有正式批准事件，C3与D3保留组长的阶段确认评论和合并事件。后续网页及91项测试对应2026年12月21日的工作区完善，未计入上述已合并PR的历史变更统计。')

heading('参考资料与文件索引')
references = [
    ('[1] 任课教师，《编译原理-期末项目(2026)》，第1–6页。', None),
    ('[2] mini-C项目仓库及源码。', 'https://github.com/revival-of-hope/minic-compiler'),
    ('[3] LLVM，Kaleidoscope第3章：AST到LLVM IR。教程为LLVM 8文档，项目实际后端采用clang 16。', 'https://releases.llvm.org/8.0.1/docs/tutorial/LangImpl03.html'),
    ('[4] Docker，How Compose works。', 'https://docs.docker.com/compose/intro/compose-application-model/'),
    ('[5] GitHub，main分支Commit历史。', 'https://github.com/revival-of-hope/minic-compiler/commits/main/'),
    ('[6] GitHub，B3 PR #7。', 'https://github.com/revival-of-hope/minic-compiler/pull/7'),
    ('[7] GitHub，C3 PR #8。', 'https://github.com/revival-of-hope/minic-compiler/pull/8'),
    ('[8] GitHub，D3 PR #9。', 'https://github.com/revival-of-hope/minic-compiler/pull/9'),
    ('[9] Python 3.13，subprocess文档；用于理解后端进程调用与超时处理。', 'https://docs.python.org/3.13/library/subprocess.html')
]
for label, url in references:
    p = para('')
    if url: link(p, label, url)
    else: p.add_run(label)
para('在线资料与GitHub截图核对日期为2026年12月21日。课程PDF及源码文件保存在仓库内；网页为本机演示地址，启动方式见第6节。')
table(['路径', '用途'], [
    ['rules/、ccgen/', '词法/语法规则、经典构造算法及独立分析器模板'],
    ['minic/、web/', '语义、IR、后端、逐步运行服务与网页'],
    ['examples/demo.mc', '覆盖课程全部语句类型的完整演示'],
    ['doc/team/协作顺序.md、A.md—D.md', '任务顺序、职责与接口交接'],
    ['doc/task1/evidence/step-tests.log', '91项完整回归原始日志'],
    ['doc/task1/evidence/step-browser.json', '浏览器逐步运行验证记录'],
    ['doc/task2/evidence/', '本报告的GitHub/网页/目录截图与事实清单']
], [3.1, 3.6])

heading('GenAI使用情况')
para('已记录的工具为OpenAI Codex。2026年12月21日的网页与报告完善阶段，Codex用于编写网页和标准库API、改为逐阶段会话、补充网页测试、整理运行与GitHub截图，以及撰写和排版本报告。网页文案使用humanizer-zh技能精简，报告制作使用documents技能。')
table(['环节', 'AI辅助内容', '采用与核对依据'], [
    ['网页与API', '绿色界面、逐步状态、产物导出', '复用既有生成器/编译器模块，以测试和页面操作核对'],
    ['测试与调试', '阶段边界、调用次数、输入修改、浏览器检查', '保留unittest日志、浏览器结果及实际截图'],
    ['报告', '技术说明、证据组织、Word排版', '对照源码、课程要求、真实PR/Commit和原始日志']
], [1.0, 2.35, 3.35])
para('Thompson、DFA、LR(1)、语义与IR核心实现在本次网页完善前已存在，现有仓库说明为“基于已有实现整理”。核心实现的原始出处与许可尚未登记，应由团队补齐准确来源。分工信息来自team文档，阶段确认来自GitHub，测试数字来自原始日志。')

doc.core_properties.title = 'mini-C 编译器生成器与编译器程序设计文档'
doc.core_properties.subject = '编译原理期末项目，第四组'
doc.core_properties.author = '第四组'
doc.core_properties.keywords = 'mini-C, LR(1), LLVM IR, 编译器生成器'
doc.core_properties.comments = '2026-12-21，依据实际代码、运行日志与GitHub记录重做。'
update = OxmlElement('w:updateFields'); update.set(qn('w:val'), 'true'); doc.settings.element.append(update)
doc.save(OUTPUT)
(EVIDENCE / 'figures.json').write_text(json.dumps(figures, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Created {OUTPUT}; figures={figure_number}, tables={len(doc.tables)}')
