import Foundation
import CoreGraphics
import CoreText
import ImageIO
import UniformTypeIdentifiers

let outPath = CommandLine.arguments[1]
let W: CGFloat = 1920
let H: CGFloat = 1140

func hex(_ s: String, _ a: CGFloat = 1.0) -> CGColor {
    var v: UInt64 = 0
    Scanner(string: s.replacingOccurrences(of: "#", with: "")).scanHexInt64(&v)
    return CGColor(srgbRed: CGFloat((v >> 16) & 0xFF) / 255,
                   green: CGFloat((v >> 8) & 0xFF) / 255,
                   blue: CGFloat(v & 0xFF) / 255, alpha: a)
}

func drawRect(_ ctx: CGContext, _ r: CGRect, fill: CGColor?, stroke: CGColor?, lw: CGFloat = 2) {
    if let f = fill {
        ctx.setFillColor(f)
        ctx.fill(r)
    }
    if let s = stroke {
        ctx.setStrokeColor(s)
        ctx.setLineWidth(lw)
        ctx.stroke(r)
    }
}

func drawText(_ ctx: CGContext, _ text: String, x: CGFloat, y: CGFloat, w: CGFloat, h: CGFloat,
              fontName: String, size: CGFloat, color: CGColor, align: CTTextAlignment = .left) {
    let font = CTFontCreateWithName(fontName as CFString, size, nil)
    var al = align
    var ls: CGFloat = 1.25
    let ps = withUnsafePointer(to: &al) { alPtr in
        withUnsafePointer(to: &ls) { lsPtr in
            let settings = [
                CTParagraphStyleSetting(spec: .alignment, valueSize: MemoryLayout<CTTextAlignment>.size, value: alPtr),
                CTParagraphStyleSetting(spec: .lineHeightMultiple, valueSize: MemoryLayout<CGFloat>.size, value: lsPtr),
            ]
            return CTParagraphStyleCreate(settings, settings.count)
        }
    }
    let attrs: [CFString: Any] = [
        kCTFontAttributeName: font,
        kCTForegroundColorAttributeName: color,
        kCTParagraphStyleAttributeName: ps,
    ]
    let attrStr = CFAttributedStringCreate(nil, text as CFString, attrs as CFDictionary)!
    let framesetter = CTFramesetterCreateWithAttributedString(attrStr)
    let fit = CTFramesetterSuggestFrameSizeWithConstraints(framesetter, CFRange(), nil, CGSize(width: w, height: 1000), nil)
    let boxH = max(fit.height + 14, size * 1.45)
    let yy = H - y - (h - boxH) / 2 - boxH
    let path = CGPath(rect: CGRect(x: x, y: yy, width: w, height: boxH), transform: nil)
    let frame = CTFramesetterCreateFrame(framesetter, CFRange(), path, nil)
    CTFrameDraw(frame, ctx)
}

func drawArrow(_ ctx: CGContext, x1: CGFloat, y1: CGFloat, x2: CGFloat, y2: CGFloat, color: CGColor, lw: CGFloat = 4) {
    let p1 = CGPoint(x: x1, y: H - y1)
    let p2 = CGPoint(x: x2, y: H - y2)
    ctx.setStrokeColor(color)
    ctx.setFillColor(color)
    ctx.setLineWidth(lw)
    ctx.move(to: p1)
    ctx.addLine(to: p2)
    ctx.strokePath()
    let ang = atan2(p2.y - p1.y, p2.x - p1.x)
    let sz: CGFloat = 16
    ctx.beginPath()
    ctx.move(to: p2)
    ctx.addLine(to: CGPoint(x: p2.x - sz * cos(ang - 0.45), y: p2.y - sz * sin(ang - 0.45)))
    ctx.addLine(to: CGPoint(x: p2.x - sz * cos(ang + 0.45), y: p2.y - sz * sin(ang + 0.45)))
    ctx.closePath()
    ctx.fillPath()
}

let cs = CGColorSpaceCreateDeviceRGB()
let ctx = CGContext(data: nil, width: Int(W), height: Int(H), bitsPerComponent: 8, bytesPerRow: 0,
                    space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!

let bg = hex("F7F6F2")
let white = hex("FFFFFF")
let tint = hex("ECF2EE")
let border = hex("CBD5CE")
let ink = hex("151B1F")
let body = hex("3D444D")
let muted = hex("6E7781")
let accent = hex("1B6B4A")

ctx.setFillColor(bg)
ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))

func topRect(_ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat) -> CGRect {
    CGRect(x: x, y: H - y - h, width: w, height: h)
}

// Stage 1 band
drawRect(ctx, topRect(36, 36, 1848, 430), fill: white, stroke: border, lw: 3)
drawRect(ctx, topRect(36, 36, 12, 430), fill: accent, stroke: nil)
drawText(ctx, "第 1 层 · 离线造工具（ccgen 生成器）", x: 84, y: 66, w: 1200, h: 52, fontName: "PingFangSC-Semibold", size: 38, color: accent)
drawText(ctx, "不写死具体语言，换一套规则文件就能造出别的分析器", x: 84, y: 122, w: 1500, h: 42, fontName: "PingFangSC-Regular", size: 28, color: muted)

let s1Boxes: [(CGFloat, CGFloat, String, String, Bool)] = [
    (84, 430, "语言规则文件", "minic.lex（27条）\nminic.grammar（37条）", false),
    (614, 520, "经典构造算法", "Thompson → 子集法 → 最小DFA\nFIRST集 → 规范 LR(1) 表", true),
    (1234, 600, "独立产出（脱离仓库可用）", "lexer.py · parser.py\n分析表 JSON · 构造报告 HTML", false),
]
for (x, w, title, sub, hl) in s1Boxes {
    drawRect(ctx, topRect(x, 196, w, 224), fill: hl ? tint : bg, stroke: hl ? accent : border, lw: hl ? 3.5 : 2.5)
    drawText(ctx, title, x: x + 24, y: 222, w: w - 48, h: 48, fontName: "PingFangSC-Semibold", size: 32, color: hl ? accent : ink, align: .center)
    drawText(ctx, sub, x: x + 24, y: 284, w: w - 48, h: 112, fontName: "PingFangSC-Regular", size: 26, color: body, align: .center)
}
drawArrow(ctx, x1: 526, y1: 308, x2: 602, y2: 308, color: accent, lw: 4.5)
drawArrow(ctx, x1: 1146, y1: 308, x2: 1222, y2: 308, color: accent, lw: 4.5)

// Connector between Stage 1 and Stage 2
drawArrow(ctx, x1: 1534, y1: 472, x2: 1534, y2: 626, color: accent, lw: 5)
drawRect(ctx, topRect(770, 514, 720, 72), fill: tint, stroke: accent, lw: 2.5)
drawText(ctx, "生成物仅用 Python 标准库，由下层按路径直接加载", x: 786, y: 524, w: 688, h: 52, fontName: "PingFangSC-Medium", size: 26, color: accent, align: .center)

// Stage 2 band
drawRect(ctx, topRect(36, 638, 1848, 466), fill: white, stroke: border, lw: 3)
drawRect(ctx, topRect(36, 638, 12, 466), fill: ink, stroke: nil)
drawText(ctx, "第 2 层 · 在线编程序（minic 编译器 + 网页实验台）", x: 84, y: 668, w: 1400, h: 52, fontName: "PingFangSC-Semibold", size: 38, color: ink)
drawText(ctx, "每步产出都落盘保存；网页端支持点一次推进一个阶段，清晰展示全过程", x: 84, y: 724, w: 1650, h: 42, fontName: "PingFangSC-Regular", size: 28, color: muted)

let s2Boxes: [(CGFloat, CGFloat, String, String, Bool)] = [
    (84, 290, "源程序", "demo.mc\n18 行源码", false),
    (438, 290, "1 词法分析", "Token 表\n86 个记号", false),
    (792, 290, "2 语法分析", "抽象语法树\n可视化 SVG", false),
    (1146, 310, "3 语义与 IR", "作用域检查\nLLVM IR (.ll)", true),
    (1520, 314, "4 编译运行", "clang -O2\n输出 15/120/1", true),
]
for (x, w, title, sub, hl) in s2Boxes {
    drawRect(ctx, topRect(x, 804, w, 246), fill: hl ? tint : bg, stroke: hl ? accent : border, lw: hl ? 3.5 : 2.5)
    drawText(ctx, title, x: x + 16, y: 836, w: w - 32, h: 48, fontName: "PingFangSC-Semibold", size: 30, color: hl ? accent : ink, align: .center)
    drawText(ctx, sub, x: x + 16, y: 904, w: w - 32, h: 112, fontName: "PingFangSC-Regular", size: 25, color: body, align: .center)
}
let xs: [(CGFloat, CGFloat)] = [(384, 428), (738, 782), (1092, 1136), (1466, 1510)]
for (a, b) in xs {
    drawArrow(ctx, x1: a, y1: 927, x2: b, y2: 927, color: ink, lw: 4)
}

let img = ctx.makeImage()!
let url = URL(fileURLWithPath: outPath)
let dest = CGImageDestinationCreateWithURL(url as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(dest, img, nil)
CGImageDestinationFinalize(dest)
print("Rendered", outPath)
