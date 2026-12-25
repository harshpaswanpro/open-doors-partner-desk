"""An Excel pipeline: who to approach, a live deal calculator, and a summary. All results are formulas."""
from __future__ import annotations

from pathlib import Path

HEAD = ["Order", "Partner", "Kind", "Shop sites seen", "Check first", "What we could offer together", "First question to ask",
        "Stage", "Contact", "Last talked", "Next step", "Next step by", "Share agreed", "Months agreed", "Shops referred", "Shops signed", "Expected sign-ups", "Highest share we can give"]
STAGE = ["To contact", "Contacted", "Talking", "Terms sent", "Live", "Not now"]
INPUTS = [("Shops that hear about us", "hear", "0%"), ("Of those, shops that reply", "reply", "0%"), ("Of those, shops that sign up", "close", "0%"),
          ("Monthly fee, Rs", "fee", "#,##0"), ("Months a shop stays", "stay", "0"), ("Margin before the partner's share", "margin", "0%"),
          ("Our setup work, Rs", "setup", "#,##0"), ("Share offered to the partner", "share", "0%"), ("Months the share is paid", "share_months", "0")]


def write(s: dict, path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    first = s["shortlist"]
    rows = [x for x in s["partners"] if x["relation"] == "open"]
    rows.sort(key=lambda x: (first.index(x["name"]) if x["name"] in first else len(first), -x["shops"]))
    dark, pale = PatternFill("solid", fgColor="0B4A41"), PatternFill("solid", fgColor="FFF6DC")
    wb = Workbook()
    ws = wb.active
    ws.title = "Partners"
    ws.append(HEAD)
    for i, x in enumerate(rows, 1):
        n, w = i + 1, x["warning"]
        note = f"Count moved from {w['was']:,} to {w['now']:,} by {w['month']}. Ask for the real number." if w else ""
        ws.append([i, x["name"], x["kind"], x["shops"], note, x["offer"], x["ask"], STAGE[0], None, None, None, None, None, None, None, None,
                   f"=D{n}*Deal!$B$2*Deal!$B$3*Deal!$B$4",
                   f'=IF(Q{n}*Deal!$B$5*Deal!$B$6*Deal!$B$7<Deal!$B$8,"Too small",MIN(1,(Q{n}*Deal!$B$5*Deal!$B$6*Deal!$B$7-Deal!$B$8)/(Q{n}*Deal!$B$5*MIN(Deal!$B$10,Deal!$B$6))))'])
    last = len(rows) + 1
    for row in ws.iter_rows(min_row=2, max_row=last):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if 8 <= c.column <= 16:
                c.fill = pale
            c.number_format = {4: "#,##0", 10: "dd mmm yyyy", 12: "dd mmm yyyy", 13: "0%", 17: "0.0", 18: "0%"}.get(c.column, "General")
    pick = DataValidation(type="list", formula1='"' + ",".join(STAGE) + '"', allow_blank=False)
    ws.add_data_validation(pick)
    pick.add(f"H2:H{last}")
    ws.freeze_panes, ws.auto_filter.ref = "C2", f"A1:{get_column_letter(len(HEAD))}{last}"

    d = wb.create_sheet("Deal")
    d.append(["Change the yellow cells. They are placeholders, not real company figures.", "Value"])
    for label, key, fmt in INPUTS:
        d.append([label, s["deal"][key]])
        d.cell(d.max_row, 2).number_format, d.cell(d.max_row, 2).fill = fmt, pale
    d.append([])
    d.append(["Partner to work out", first[0]])
    d.cell(12, 2).fill = pale
    who = DataValidation(type="list", formula1=f"Partners!$B$2:$B${last}", allow_blank=False)
    d.add_data_validation(who)
    who.add("B12")
    for label, f, fmt in [
        ("Shop sites seen", f"=INDEX(Partners!D2:D{last},MATCH(B12,Partners!B2:B{last},0))", "#,##0"),
        ("Expected sign-ups", "=B13*B2*B3*B4", "0.0"),
        ("Partner earns, Rs", "=B14*B5*MIN(B10,B6)*B9", "#,##0"),
        ("We keep after setup, Rs", "=B14*B5*B6*B7-B15-B8", "#,##0"),
        ("Smallest partner worth the setup, shop sites", "=B8/(B2*B3*B4*B5*(B6*B7-MIN(B10,B6)*B9))", "#,##0"),
    ]:
        d.append([label, f])
        d.cell(d.max_row, 2).number_format = fmt

    m = wb.create_sheet("Summary")
    lines = [("Partners listed", f"=COUNTA(Partners!B2:B{last})", "0")] + [(k, f'=COUNTIF(Partners!H2:H{last},"{k}")', "0") for k in STAGE]
    lines += [("Next steps overdue", f'=COUNTIFS(Partners!L2:L{last},"<"&TODAY(),Partners!L2:L{last},">0",Partners!H2:H{last},"<>Live",Partners!H2:H{last},"<>Not now")', "0"),
              ("Shops referred", f"=SUM(Partners!O2:O{last})", "#,##0"), ("Shops signed", f"=SUM(Partners!P2:P{last})", "#,##0"),
              ("Signed out of referred", '=IF(B9=0,"",B10/B9)', "0%")]
    for a, b, fmt in lines:
        m.append([a, b])
        m.cell(m.max_row, 2).number_format = fmt
    for sheet, widths in ((ws, (7, 24, 18, 11, 34, 42, 42, 13, 20, 13, 30, 13, 9, 9, 10, 10, 11, 13)), (d, (62, 24)), (m, (30, 12))):
        for col, w in enumerate(widths, 1):
            sheet.column_dimensions[get_column_letter(col)].width = w
    for c in [*ws[1], *d[1]]:
        c.font, c.fill, c.alignment = Font(bold=True, color="FFFFFF"), dark, Alignment(wrap_text=True, vertical="center")
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)