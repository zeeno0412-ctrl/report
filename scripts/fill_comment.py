"""발주자 행 검수의견 칸에 '이상 없음'을 기재하고, 서명 칸은 서명 필드로 남긴다."""
import io, os
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (DictionaryObject, NameObject, ArrayObject,
                           FloatObject, TextStringObject, NumberObject)
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

SRC = "/root/.claude/uploads/dbe50198-09b0-569e-9cf2-891adf1242b2"
OUT = "/home/user/report/out"
os.makedirs(OUT, exist_ok=True)

pdfmetrics.registerFont(TTFont("KR", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
                               subfontIndex=0))

SIG_COL = (305.7, 432.1)
CMT_COL = (432.6, 565.6)
PAD, TEXT, SIZE = 3.5, "이상 없음", 11

JOBS = [
    dict(src="a4a97ca7-GS_______________________26_07_.pdf",
         out="업무수행내역서_뷰티트렌드분석플랫폼_2026-07_서명요청.pdf", row=(55.5, 88.1)),
    dict(src="edd66661-GS_____________________26_07_.pdf",
         out="업무수행내역서_트렌드분석플랫폼_트렌즈_2026-07_서명요청.pdf", row=(48.6, 81.2)),
]

for job in JOBS:
    reader = PdfReader(os.path.join(SRC, job["src"]))
    w, h = (float(reader.pages[0].mediabox.width),
            float(reader.pages[0].mediabox.height))
    y0, y1 = job["row"]

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(w, h))
    c.setFont("KR", SIZE)
    c.setFillColorRGB(0, 0, 0)
    # 검수의견 칸 가운데 정렬 (글자 높이 보정: baseline = 중앙 - 0.36*size)
    c.drawCentredString(sum(CMT_COL) / 2, (y0 + y1) / 2 - SIZE * 0.36, TEXT)
    c.save()
    buf.seek(0)

    writer = PdfWriter(clone_from=reader)
    page = writer.pages[0]
    page.merge_page(PdfReader(buf).pages[0])

    sig = DictionaryObject({
        NameObject("/Type"): NameObject("/Annot"),
        NameObject("/Subtype"): NameObject("/Widget"),
        NameObject("/FT"): NameObject("/Sig"),
        NameObject("/T"): TextStringObject("서명_발주자"),
        NameObject("/TU"): TextStringObject("서은영 (GS리테일) 서명란 — 본인이 직접 서명해 주세요"),
        NameObject("/F"): NumberObject(4),
        NameObject("/P"): page.indirect_reference,
        NameObject("/Rect"): ArrayObject([
            FloatObject(SIG_COL[0] + PAD), FloatObject(y0 + PAD),
            FloatObject(SIG_COL[1] - PAD), FloatObject(y1 - PAD)]),
    })
    ref = writer._add_object(sig)
    page[NameObject("/Annots")] = ArrayObject(
        list(page.get("/Annots", ArrayObject())) + [ref])
    writer._root_object[NameObject("/AcroForm")] = writer._add_object(
        DictionaryObject({NameObject("/Fields"): ArrayObject([ref]),
                          NameObject("/SigFlags"): NumberObject(3)}))

    dest = os.path.join(OUT, job["out"])
    with open(dest, "wb") as fh:
        writer.write(fh)
    print("wrote", dest)
