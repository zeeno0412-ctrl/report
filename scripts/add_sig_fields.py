from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    DictionaryObject, NameObject, ArrayObject, FloatObject,
    TextStringObject, NumberObject, BooleanObject,
)
import os

SRC = "/root/.claude/uploads/dbe50198-09b0-569e-9cf2-891adf1242b2"
OUT = "/home/user/report/out"
os.makedirs(OUT, exist_ok=True)

# 서명 열: x 305.7 ~ 432.1 (두 파일 공통). 행 y는 파일별로 다름.
SIGCOL = (305.7, 432.1)
JOBS = [
    dict(
        src="a4a97ca7-GS_______________________26_07_.pdf",
        out="업무수행내역서_뷰티트렌드분석플랫폼_2026-07_서명요청.pdf",
        rows=[("공급자", 88.6, 121.2, "박정호 (뉴엔에이아이)"),
              ("발주자", 55.5,  88.1, "서은영 (GS리테일)")],
    ),
    dict(
        src="edd66661-GS_____________________26_07_.pdf",
        out="업무수행내역서_트렌드분석플랫폼_트렌즈_2026-07_서명요청.pdf",
        rows=[("공급자", 81.7, 114.3, "박정호 (뉴엔에이아이)"),
              ("발주자", 48.6,  81.2, "서은영 (GS리테일)")],
    ),
]

PAD = 3.5  # 셀 테두리와 겹치지 않도록 안쪽 여백

for job in JOBS:
    reader = PdfReader(os.path.join(SRC, job["src"]))
    writer = PdfWriter(clone_from=reader)
    page = writer.pages[0]
    page_ref = page.indirect_reference

    fields = ArrayObject()
    for role, y0, y1, who in job["rows"]:
        widget = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"),
            NameObject("/Subtype"): NameObject("/Widget"),
            NameObject("/FT"): NameObject("/Sig"),
            NameObject("/T"): TextStringObject(f"서명_{role}"),
            NameObject("/TU"): TextStringObject(f"{who} 서명란 — 본인이 직접 서명해 주세요"),
            NameObject("/F"): NumberObject(4),  # print
            NameObject("/P"): page_ref,
            NameObject("/Rect"): ArrayObject([
                FloatObject(SIGCOL[0] + PAD), FloatObject(y0 + PAD),
                FloatObject(SIGCOL[1] - PAD), FloatObject(y1 - PAD),
            ]),
        })
        ref = writer._add_object(widget)
        fields.append(ref)
        page[NameObject("/Annots")] = ArrayObject(
            list(page.get("/Annots", ArrayObject())) + [ref]
        )

    acro = DictionaryObject({
        NameObject("/Fields"): fields,
        NameObject("/SigFlags"): NumberObject(3),  # 서명 존재 + 추가변경 금지
    })
    writer._root_object[NameObject("/AcroForm")] = writer._add_object(acro)
    writer._root_object[NameObject("/NeedAppearances")] = BooleanObject(True)

    dest = os.path.join(OUT, job["out"])
    with open(dest, "wb") as fh:
        writer.write(fh)
    print("wrote", dest)
