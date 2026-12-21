from dataclasses import dataclass, field
import datetime
import hashlib
from pathlib import Path
import struct
from xml.sax.saxutils import escape
import zipfile

EMU_IN = 914400
EMU_PT = 12700
W_EMU = 12192000
H_EMU = 6858000

FONT_SANS = 'PingFang SC'
FONT_MONO = 'Menlo'

PALETTE = {
    'paper': 'F7F6F2',
    'tint': 'ECF2EE',
    'hairline': 'D4DCD6',
    'muted': '6E7781',
    'body': '3D444D',
    'dark_rule': '2C343A',
    'dark_card': '1D252B',
    'ink': '151B1F',
    'accent': '1B6B4A',
    'accent_bright': '48B884',
    'white': 'FFFFFF',
}


def emu(val):
    return int(round(val * EMU_IN))


def pt_emu(val):
    return int(round(val * EMU_PT))


def col(name):
    return PALETTE.get(name, name.lstrip('#').upper())


def xesc(text):
    clean = ''.join(ch for ch in text if ch in ('\t', '\n', '\r') or ord(ch) >= 0x20)
    return escape(clean, {'"': '&quot;', "'": '&apos;'})


def png_size(path):
    with Path(path).open('rb') as f:
        hdr = f.read(24)
    return struct.unpack('>II', hdr[16:24])


@dataclass
class Run:
    text: str
    size: float = 16.0
    font: str = FONT_SANS
    color: str = 'ink'
    bold: bool = False
    spc: int = 0

    def xml(self):
        c = col(self.color)
        b = ' b="1"' if self.bold else ''
        sp = f' spc="{self.spc}"' if self.spc else ''
        sz = int(round(self.size * 100))
        return (
            f'<a:r><a:rPr lang="zh-CN" sz="{sz}"{b}{sp} dirty="0">'
            f'<a:solidFill><a:srgbClr val="{c}"/></a:solidFill>'
            f'<a:latin typeface="{self.font}"/><a:ea typeface="{self.font}"/>'
            f'<a:cs typeface="{self.font}"/></a:rPr>'
            f'<a:t>{xesc(self.text)}</a:t></a:r>'
        )


@dataclass
class Para:
    runs: list = field(default_factory=list)
    align: str = 'l'
    line_spacing: float = 1.25
    space_before: float = 0.0
    space_after: float = 0.0

    def xml(self):
        ppr = f'<a:pPr algn="{self.align}"><a:lnSpc><a:spcPct val="{int(round(self.line_spacing * 100000))}"/></a:lnSpc>'
        if self.space_before:
            ppr += f'<a:spcBef><a:spcPts val="{int(round(self.space_before * 100))}"/></a:spcBef>'
        if self.space_after:
            ppr += f'<a:spcAft><a:spcPts val="{int(round(self.space_after * 100))}"/></a:spcAft>'
        ppr += '</a:pPr>'
        body = ''.join(r.xml() for r in self.runs) if self.runs else '<a:endParaRPr lang="zh-CN"/>'
        return f'<a:p>{ppr}{body}</a:p>'


def _ln(tag, spec):
    if not spec:
        return f'<{tag} w="0"><a:noFill/></{tag}>'
    color, pt = spec
    return f'<{tag} w="{pt_emu(pt)}" cap="flat" cmpd="sng" algn="ctr"><a:solidFill><a:srgbClr val="{col(color)}"/></a:solidFill><a:prstDash val="solid"/></{tag}>'


class Slide:
    def __init__(self, deck, bg='paper'):
        self.deck = deck
        self.bg = col(bg)
        self.shapes = []
        self.img_rels = []
        self.media_map = {}
        self.notes = ''
        self._id = 1

    def _nid(self):
        self._id += 1
        return self._id

    def set_notes(self, text):
        self.notes = text

    def rect(self, x, y, w, h, fill=None, line=None, line_pt=1.0, name='rect'):
        sid = self._nid()
        fl = f'<a:solidFill><a:srgbClr val="{col(fill)}"/></a:solidFill>' if fill else '<a:noFill/>'
        ln = _ln('a:ln', (line, line_pt) if line else None)
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{xesc(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{fl}{ln}</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
        )

    def hline(self, x, y, w, color='hairline', pt=0.8):
        self.rect(x, y, w, max(pt / 72.0, 0.01), fill=color, name='hline')

    def vline(self, x, y, h, color='hairline', pt=0.8):
        self.rect(x, y, max(pt / 72.0, 0.01), h, fill=color, name='vline')

    def text(self, x, y, w, h, content, align='l', valign='t', line_spacing=1.25,
             fill=None, line=None, line_pt=0.8, pad=(0.0, 0.0, 0.0, 0.0), name='text'):
        sid = self._nid()
        if isinstance(content, Run):
            paras = [Para([content], align=align, line_spacing=line_spacing)]
        elif isinstance(content, Para):
            paras = [content]
        elif content and isinstance(content[0], Para):
            paras = content
        else:
            paras = [Para(list(content), align=align, line_spacing=line_spacing)]
        fl = f'<a:solidFill><a:srgbClr val="{col(fill)}"/></a:solidFill>' if fill else '<a:noFill/>'
        ln = _ln('a:ln', (line, line_pt) if line else None)
        pl, pt_, pr, pb = pad
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{xesc(name)}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{fl}{ln}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="{emu(pl)}" tIns="{emu(pt_)}" rIns="{emu(pr)}" bIns="{emu(pb)}" anchor="{valign}"/>'
            f'<a:lstStyle/>{"".join(p.xml() for p in paras)}</p:txBody></p:sp>'
        )

    def table(self, x, y, col_w, row_h, rows, header_fill='tint', rule_strong='ink',
              rule_thin='hairline', text_color='ink', body_size=14.5, header_size=14.5,
              accent_row=None, dark=False):
        sid = self._nid()
        tw, th = sum(col_w), sum(row_h)
        grid = ''.join(f'<a:gridCol w="{emu(w)}"/>' for w in col_w)
        trs = []
        for r_i, row in enumerate(rows):
            is_h = r_i == 0
            is_a = accent_row == r_i
            tcs = []
            for c_i, val in enumerate(row):
                fg = ('accent_bright' if dark else 'accent') if (is_a and c_i == 0) else (
                    ('white' if dark else text_color) if (is_h or is_a) else ('paper' if dark else 'body')
                )
                sz = header_size if is_h else body_size
                bold = is_h or is_a
                bg = header_fill if is_h else (('dark_card' if dark else 'tint') if is_a else None)
                fl = f'<a:solidFill><a:srgbClr val="{col(bg)}"/></a:solidFill>' if bg else '<a:noFill/>'
                bt = (rule_strong, 1.2) if r_i == 0 else None
                bb = (rule_strong, 1.0) if (is_h or r_i == len(rows) - 1) else (rule_thin, 0.6)
                ps = [Para([Run(ln_, sz, FONT_SANS, fg, bold)], line_spacing=1.18) for ln_ in str(val).split('\n')]
                tc_pr = (
                    f'<a:tcPr marL="{emu(0.10)}" marR="{emu(0.10)}" marT="{emu(0.08)}" marB="{emu(0.08)}" anchor="ctr">'
                    f'{_ln("a:lnL", None)}{_ln("a:lnR", None)}{_ln("a:lnT", bt)}{_ln("a:lnB", bb)}{fl}</a:tcPr>'
                )
                tcs.append(f'<a:tc><a:txBody><a:bodyPr wrap="square" rtlCol="0"/><a:lstStyle/>{"".join(p.xml() for p in ps)}</a:txBody>{tc_pr}</a:tc>')
            trs.append(f'<a:tr h="{emu(row_h[r_i])}">{"".join(tcs)}</a:tr>')
        self.shapes.append(
            f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{sid}" name="table"/>'
            f'<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(tw)}" cy="{emu(th)}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr firstRow="1" bandRow="0"/><a:tblGrid>{grid}</a:tblGrid>{"".join(trs)}</a:tbl>'
            f'</a:graphicData></a:graphic></p:graphicFrame>'
        )

    def image(self, path, x, y, max_w, max_h, align_h='ctr', align_v='ctr', border='hairline', border_pt=0.8):
        p = Path(path)
        pw, ph = png_size(p)
        sc = min(max_w / pw, max_h / ph)
        w, h = pw * sc, ph * sc
        px = x + (max_w - w) / 2 if align_h == 'ctr' else (x + max_w - w if align_h == 'r' else x)
        py = y + (max_h - h) / 2 if align_v == 'ctr' else (y + max_h - h if align_v == 'b' else y)
        mname = self.deck.register_image(p)
        if mname in self.media_map:
            rid = self.media_map[mname]
        else:
            rid = f'rId{3 + len(self.img_rels)}'
            self.img_rels.append((rid, f'../media/{mname}'))
            self.media_map[mname] = rid
        sid = self._nid()
        ln = _ln('a:ln', (border, border_pt) if border else None)
        self.shapes.append(
            f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="{xesc(p.stem)}" descr="{xesc(p.stem)}"/>'
            f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{emu(px)}" y="{emu(py)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{ln}</p:spPr></p:pic>'
        )
        return px, py, w, h

    def slide_xml(self):
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            f'<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="{self.bg}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
            f'<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            f'{"".join(self.shapes)}</p:spTree></p:cSld>'
            '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'
        )

    def rels_xml(self, idx):
        rels = [
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>',
            f'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="../notesSlides/notesSlide{idx}.xml"/>',
        ]
        for rid, tgt in self.img_rels:
            rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{tgt}"/>')
        return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(rels) + '</Relationships>'

    def notes_xml(self):
        ps = ''.join(f'<a:p><a:r><a:rPr lang="zh-CN" sz="1200"/><a:t>{xesc(line)}</a:t></a:r></a:p>' for line in (self.notes or ' ').split('\n'))
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:notes xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            '<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
            '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>'
            '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/>{ps}</p:txBody></p:sp>'
            '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>'
        )

    def notes_rels_xml(self, idx):
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" Target="../notesMasters/notesMaster1.xml"/>'
            f'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="../slides/slide{idx}.xml"/>'
            '</Relationships>'
        )


class Deck:
    def __init__(self, title, author='第四组'):
        self.title = title
        self.author = author
        self.slides = []
        self.media = {}
        self.media_by_hash = {}

    def slide(self, bg='paper'):
        s = Slide(self, bg=bg)
        self.slides.append(s)
        return s

    def register_image(self, path):
        raw = Path(path).read_bytes()
        h = hashlib.sha256(raw).hexdigest()
        if h not in self.media_by_hash:
            name = f'image{len(self.media) + 1}.png'
            self.media[name] = raw
            self.media_by_hash[h] = name
        return self.media_by_hash[h]

    def save(self, out_path):
        now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        n = len(self.slides)
        ct_overrides = [
            '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
            '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
            '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
            '<Override PartName="/ppt/notesMasters/notesMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesMaster+xml"/>',
            '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
            '<Override PartName="/ppt/presProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"/>',
            '<Override PartName="/ppt/viewProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"/>',
            '<Override PartName="/ppt/tableStyles.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"/>',
            '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>',
            '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>',
        ]
        sld_ids, pres_rels = [], [
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>',
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" Target="notesMasters/notesMaster1.xml"/>',
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/presProps" Target="presProps.xml"/>',
            '<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/viewProps" Target="viewProps.xml"/>',
            '<Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/tableStyles" Target="tableStyles.xml"/>',
            '<Relationship Id="rId6" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>',
        ]
        for i in range(1, n + 1):
            rid = f'rId{6 + i}'
            sld_ids.append(f'<p:sldId id="{255 + i}" r:id="{rid}"/>')
            pres_rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>')
            ct_overrides.append(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>')
            ct_overrides.append(f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>')

        out = Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('[Content_Types].xml',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Default Extension="png" ContentType="image/png"/>'
                f'{"".join(ct_overrides)}</Types>')
            z.writestr('_rels/.rels',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
                '</Relationships>')
            z.writestr('docProps/core.xml',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
                f'<dc:title>{xesc(self.title)}</dc:title><dc:creator>{xesc(self.author)}</dc:creator>'
                f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
                f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified></cp:coreProperties>')
            z.writestr('docProps/app.xml',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
                f'<Application>minic-deck</Application><Slides>{n}</Slides><Notes>{n}</Notes></Properties>')
            z.writestr('ppt/presentation.xml',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" saveSubsetFonts="1">'
                '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
                '<p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst>'
                f'<p:sldIdLst>{"".join(sld_ids)}</p:sldIdLst>'
                f'<p:sldSz cx="{W_EMU}" cy="{H_EMU}"/>'
                '<p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
            z.writestr('ppt/_rels/presentation.xml.rels',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                f'{"".join(pres_rels)}</Relationships>')
            z.writestr('ppt/theme/theme1.xml',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="MiniC">'
                '<a:themeElements><a:clrScheme name="MiniC">'
                '<a:dk1><a:srgbClr val="151B1F"/></a:dk1><a:lt1><a:srgbClr val="F7F6F2"/></a:lt1>'
                '<a:dk2><a:srgbClr val="3D444D"/></a:dk2><a:lt2><a:srgbClr val="ECF2EE"/></a:lt2>'
                '<a:accent1><a:srgbClr val="1B6B4A"/></a:accent1><a:accent2><a:srgbClr val="48B884"/></a:accent2>'
                '<a:accent3><a:srgbClr val="6E7781"/></a:accent3><a:accent4><a:srgbClr val="D4DCD6"/></a:accent4>'
                '<a:accent5><a:srgbClr val="2C343A"/></a:accent5><a:accent6><a:srgbClr val="FFFFFF"/></a:accent6>'
                '<a:hlink><a:srgbClr val="1B6B4A"/></a:hlink><a:folHlink><a:srgbClr val="3D444D"/></a:folHlink>'
                '</a:clrScheme><a:fontScheme name="MiniC">'
                f'<a:majorFont><a:latin typeface="{FONT_SANS}"/><a:ea typeface="{FONT_SANS}"/><a:cs typeface="{FONT_SANS}"/></a:majorFont>'
                f'<a:minorFont><a:latin typeface="{FONT_SANS}"/><a:ea typeface="{FONT_SANS}"/><a:cs typeface="{FONT_SANS}"/></a:minorFont>'
                '</a:fontScheme><a:fmtScheme name="MiniC">'
                '<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
                '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
                '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
                '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>'
                '</a:fmtScheme></a:themeElements></a:theme>')
            z.writestr('ppt/slideMasters/slideMaster1.xml',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                '<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="F7F6F2"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
                '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>'
                '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
                '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>')
            z.writestr('ppt/slideMasters/_rels/slideMaster1.xml.rels',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
                '</Relationships>')
            z.writestr('ppt/slideLayouts/slideLayout1.xml',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">'
                '<p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>'
                '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
            z.writestr('ppt/slideLayouts/_rels/slideLayout1.xml.rels',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
                '</Relationships>')
            z.writestr('ppt/notesMasters/notesMaster1.xml',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:notesMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                '<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>'
                '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/></p:notesMaster>')
            z.writestr('ppt/notesMasters/_rels/notesMaster1.xml.rels',
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
                '</Relationships>')
            z.writestr('ppt/presProps.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentationPr xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"/>')
            z.writestr('ppt/viewProps.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:viewPr xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"/>')
            z.writestr('ppt/tableStyles.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>')
            for mname, raw in self.media.items():
                z.writestr(f'ppt/media/{mname}', raw)
            for idx, s in enumerate(self.slides, 1):
                z.writestr(f'ppt/slides/slide{idx}.xml', s.slide_xml())
                z.writestr(f'ppt/slides/_rels/slide{idx}.xml.rels', s.rels_xml(idx))
                z.writestr(f'ppt/notesSlides/notesSlide{idx}.xml', s.notes_xml())
                z.writestr(f'ppt/notesSlides/_rels/notesSlide{idx}.xml.rels', s.notes_rels_xml(idx))
        return out
