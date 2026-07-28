"""업무수행내역서 발주자 행에 서명/검수의견 입력 필드를 추가한다.

공급자(뉴엔에이아이) 행은 원본에 이미 서명 이미지가 삽입되어 있으므로 건드리지 않는다.
"""
from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    DictionaryObject, NameObject, ArrayObject, FloatObject,
    TextStringObject, NumberObject, BooleanObject,
)
import os

SRC = "/root/.claude/uploads/dbe50198-09b0-569e-9cf2-891adf1242b2"
OUT = "/home/user/report/out"
os.makedirs(OUT, exist_ok=True)

SIG_COL = (305.7, 432.1)   # 서명 열
CMT_COL = (432.6, 565.6)   # 검수의견 열
PAD = 3.5

JOBS = [
    dict(src="a4a97ca7-GS_______________________26_07_.pdf",
         out="업무수행내역서_뷰티트렌드분석플랫폼_2026-07_서명요청.pdf",
         row=(55.5, 88.1)),   # 발주자 행 (공급자 행은 서명 완료)
    dict(src="edd66661-GS_____________________26_07_.pdf",
         out="업무수행내역서_트렌드분석플랫폼_트렌즈_2026-07_서명요청.pdf",
         row=(48.6, 81.2)),
]

WHO = "서은영 (GS리테일)"


def widget(ft, name, tip, col, row, page_ref, extra=None):
    y0, y1 = row
    d = DictionaryObject({
        NameObject("/Type"): NameObject("/Annot"),
        NameObject("/Subtype"): NameObject("/Widget"),
        NameObject("/FT"): NameObject(ft),
        NameObject("/T"): TextStringObject(name),
        NameObject("/TU"): TextStringObject(tip),
        NameObject("/F"): NumberObject(4),
        NameObject("/P"): page_ref,
        NameObject("/Rect"): ArrayObject([
            FloatObject(col[0] + PAD), FloatObject(y0 + PAD),
            FloatObject(col[1] - PAD), FloatObject(y1 - PAD),
        ]),
    })
    if extra:
        d.update(extra)
    return d


for job in JOBS:
    reader = PdfReader(os.path.join(SRC, job["src"]))
    writer = PdfWriter(clone_from=reader)
    page = writer.pages[0]
    page_ref = page.indirect_reference

    specs = [
        widget("/Sig", "서명_발주자", f"{WHO} 서명란 — 본인이 직접 서명해 주세요",
               SIG_COL, job["row"], page_ref),
        widget("/Tx", "검수의견_발주자", f"{WHO} 검수의견",
               CMT_COL, job["row"], page_ref,
               {NameObject("/DA"): TextStringObject("/Helv 10 Tf 0 g"),
                NameObject("/Q"): NumberObject(1)}),  # 가운데 정렬
    ]

    fields = ArrayObject()
    for w in specs:
        ref = writer._add_object(w)
        fields.append(ref)
        page[NameObject("/Annots")] = ArrayObject(
            list(page.get("/Annots", ArrayObject())) + [ref])

    writer._root_object[NameObject("/AcroForm")] = writer._add_object(
        DictionaryObject({
            NameObject("/Fields"): fields,
            NameObject("/SigFlags"): NumberObject(3),
        }))
    writer._root_object[NameObject("/NeedAppearances")] = BooleanObject(True)

    dest = os.path.join(OUT, job["out"])
    with open(dest, "wb") as fh:
        writer.write(fh)
    print("wrote", dest)
