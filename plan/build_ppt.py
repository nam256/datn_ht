# -*- coding: utf-8 -*-
"""16 slide bảo vệ, nói trong 5 phút. Sửa HO_TEN, MSSV, GVHD rồi chạy lại."""

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

W, H = 13.333, 7.5
NAVY = RGBColor(0x10, 0x1C, 0x2E)
NAVY_2 = RGBColor(0x1A, 0x2C, 0x44)
GREEN = RGBColor(0x0E, 0x6B, 0x4F)
INK = RGBColor(0x1B, 0x24, 0x30)
MUTED = RGBColor(0x5E, 0x6A, 0x76)
WHITE = RGBColor(0xFF, 0xFC, 0xF8)
PAPER = RGBColor(0xF6, 0xF3, 0xEC)
LINE = RGBColor(0xE3, 0xDB, 0xD0)
GOLD = RGBColor(0xC4, 0xA3, 0x6A)
SOFT = RGBColor(0xE7, 0xF2, 0xEC)
AMBER = RGBColor(0x8A, 0x5A, 0x1E)

HO_TEN = "Lê Đức Nam"
MSSV = "1050080064"
GVHD = "ThS. Vũ Khánh Tường Vân"
FONT = "Segoe UI"


def _run(paragraph, text, size, bold, color):
    run = paragraph.add_run()
    run.text = text
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    for tag in ("latin", "ea", "cs"):
        node = rpr.find(qn(f"a:{tag}"))
        if node is None:
            node = rpr.makeelement(qn(f"a:{tag}"), {qn("a:typeface"): FONT})
            rpr.append(node)
        else:
            node.set("typeface", FONT)


def text(slide, l, t, w, h, lines, align=PP_ALIGN.LEFT, anchor="t"):
    shape = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = shape.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    tf._txBody.bodyPr.set("anchor", anchor)
    for i, line in enumerate(lines):
        content, size, bold, color = line
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        _run(p, content, size, bold, color)
    return shape


def box(slide, l, t, w, h, fill):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    return shape


def notes(slide, body):
    slide.notes_slide.notes_text_frame.text = body


def blank(prs, ornament=True):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER
    if ornament:
        wash = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(12.05), Inches(6.45), Inches(2.4), Inches(2.4)
        )
        wash.fill.solid()
        wash.fill.fore_color.rgb = RGBColor(0xE5, 0xF0, 0xE9)
        wash.line.fill.background()
    return slide


def heading(slide, n, title):
    box(slide, 0, 0, W, 1.18, NAVY)
    box(slide, 0, 1.18, W, 0.06, GREEN)
    box(slide, 0, 0, 0.1, 1.18, GOLD)
    text(slide, 0.42, 0.22, 10.5, 0.78, [(title, 28, True, WHITE)], anchor="ctr")
    text(slide, 11.35, 0.32, 1.55, 0.52, [(f"{n:02d}", 22, True, GOLD)], align=PP_ALIGN.RIGHT)


def rules(slide, lines):
    for i, line in enumerate(lines):
        y = 1.58 + i * 1.28
        box(slide, 0.48, y, 12.35, 1.1, WHITE)
        circ = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(0.72), Inches(y + 0.28), Inches(0.54), Inches(0.54)
        )
        circ.fill.solid()
        circ.fill.fore_color.rgb = GREEN
        circ.line.fill.background()
        text(slide, 0.72, y + 0.36, 0.54, 0.38, [(str(i + 1), 16, True, WHITE)], align=PP_ALIGN.CENTER)
        text(slide, 1.5, y, 10.9, 1.1, [(line, 20, False, INK)], anchor="ctr")


def build():
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)
    prs.core_properties.title = "Quản lý kho và giám sát điểm kiểm soát giới hạn"
    prs.core_properties.subject = "Oxeyns Long An — Lê Đức Nam"
    prs.core_properties.author = "Lê Đức Nam"

    # 1 tiêu đề
    s = blank(prs, ornament=False)
    s.background.fill.fore_color.rgb = NAVY
    box(s, 0, 0, 0.12, H, GREEN)
    text(s, 0.7, 0.42, 11.8, 0.3, [("KHÓA LUẬN TỐT NGHIỆP  ·  KHOA CÔNG NGHỆ THÔNG TIN", 13, True, GOLD)])
    text(s, 0.7, 0.9, 12.0, 1.7, [
        ("Xây dựng hệ thống quản lý kho", 32, True, WHITE),
        ("và giám sát điểm kiểm soát giới hạn", 32, True, WHITE),
    ])
    box(s, 0.7, 2.75, 1.7, 0.035, GOLD)
    text(s, 0.7, 2.95, 12.0, 0.4, [("Oxeyns Long An  ·  t-Cinnamic Aldehyde từ tinh dầu quế", 18, False, RGBColor(0xE4, 0xD3, 0xB0))])
    for i, (name, sub) in enumerate((
        ("Phần 1", "Quản lý kho theo lô"),
        ("Phần 2", "Giám sát hai giới hạn đo"),
    )):
        x = 0.7 + i * 6.15
        box(s, x, 3.6, 5.9, 1.25, NAVY_2)
        box(s, x, 3.6, 0.08, 1.25, GREEN)
        text(s, x + 0.3, 3.75, 5.3, 0.35, [(name, 14, True, GOLD)])
        text(s, x + 0.3, 4.12, 5.3, 0.5, [(sub, 22, True, WHITE)])
    box(s, 0, 5.85, W, 1.65, RGBColor(0x0C, 0x16, 0x26))
    box(s, 0, 5.85, W, 0.015, GREEN)
    text(s, 0.7, 6.05, 8.5, 1.2, [
        (f"{HO_TEN}    ·    {MSSV}", 18, True, WHITE),
        (f"Giảng viên hướng dẫn:  {GVHD}", 16, False, RGBColor(0xD5, 0xDE, 0xE8)),
        ("Trường Đại học Tài nguyên và Môi trường TP.HCM", 16, False, RGBColor(0xD5, 0xDE, 0xE8)),
    ])
    text(s, 9.2, 6.45, 3.6, 0.45, [("Tháng 10 / 2026", 16, True, GOLD)], align=PP_ALIGN.RIGHT)
    notes(s, "Em xin trình bày đề tài xây dựng hệ thống quản lý kho và giám sát điểm kiểm soát giới hạn, tại Oxeyns Long An, cho sản phẩm t-Cinnamic Aldehyde. Đề tài có hai phần: quản lý kho theo lô, và giám sát hai giới hạn đo.\n\n~20 giây.")

    # 2 hai phần
    s = blank(prs)
    heading(s, 2, "Đề tài gồm hai phần")
    box(s, 0.48, 1.55, 6.05, 4.35, WHITE)
    box(s, 0.48, 1.55, 6.05, 0.08, GREEN)
    text(s, 0.75, 1.85, 5.5, 0.4, [("Quản lý kho", 24, True, NAVY)])
    for i, line in enumerate(("Nhập, tồn, xuất theo từng lô", "Biết lượng đang có và lượng đã hứa", "Hàng sắp hết hạn được xuất trước")):
        text(s, 0.75, 2.5 + i * 0.85, 5.5, 0.6, [(line, 18, False, INK)])
    box(s, 6.75, 1.55, 6.05, 4.35, WHITE)
    box(s, 6.75, 1.55, 6.05, 0.08, GREEN)
    text(s, 7.05, 1.85, 5.5, 0.4, [("Giám sát giới hạn", 24, True, NAVY)])
    for i, line in enumerate(("Hai ngưỡng đo của nhà máy", "Máy so số, người không tự gõ đạt", "Lô lệch không được đem đi dùng")):
        text(s, 7.05, 2.5 + i * 0.85, 5.5, 0.6, [(line, 18, False, INK)])
    text(s, 0.55, 6.1, 12.2, 0.55, [("Trước đây cả hai phần nằm ở phiếu giấy và Excel, không cùng một chỗ.", 18, False, MUTED)])
    notes(s, "Phần kho trả lời còn bao nhiêu, lô nào xuất trước. Phần giám sát trả lời lô đó có được dùng không. Trước đây phiếu giấy và Excel không nằm cùng một chỗ.\n\n~20 giây. Tổng 0:40.")

    # 3 quản lý kho
    s = blank(prs)
    heading(s, 3, "Phần kho: nhập, tồn, xuất")
    rules(s, [
        "Mỗi lần nhập tạo một lô và một phiếu nhập",
        "Tồn có ba số: đang có, đã hứa, còn dùng được",
        "Xuất gắn với mẻ sản xuất, không xuất chung chung",
        "Tồn xuống dưới mức tối thiểu thì có yêu cầu mua",
    ])
    notes(s, "Kho không còn sửa Excel sau. Nhập ra lô và phiếu. Màn tồn có ba số. Xuất phải gắn với mẻ. Hết hàng thì hệ thống lập yêu cầu mua.\n\n~20 giây. Tổng 1:00.")

    # 4 lô và giữ chỗ
    s = blank(prs)
    heading(s, 4, "Phần kho: lô nào được xuất")
    rules(s, [
        "Mỗi lô có mã, ngày sản xuất và hạn dùng",
        "Chọn lô hết hạn sớm, không chọn lô nhập trước",
        "Lượng còn dùng bằng đang có trừ phần đã hứa",
        "Không đủ hàng thì hủy cả lệnh, không giữ một phần",
    ])
    notes(s, "Khi duyệt lệnh sản xuất, hệ thống hứa trước những lô hết hạn sớm. Nếu không đủ thì không giữ dở. Hai lệnh cùng hứa một lượng được khóa ở bản demo.\n\n~20 giây. Tổng 1:20.")

    # 5 hai giới hạn
    s = blank(prs)
    heading(s, 5, "Phần giám sát: hai giới hạn")
    box(s, 0.48, 1.55, 6.05, 4.5, WHITE)
    box(s, 0.48, 1.55, 0.08, 4.5, GREEN)
    text(s, 0.85, 1.8, 5.4, 0.35, [("Giới hạn 1  ·  Khi nhận tinh dầu quế", 15, True, GREEN)])
    text(s, 0.85, 2.35, 5.4, 0.4, [("Chỉ số phóng xạ C14", 16, False, MUTED)])
    text(s, 0.85, 2.85, 5.4, 0.75, [("13,02 – 14,39", 32, True, NAVY)])
    text(s, 0.85, 3.7, 5.4, 0.8, [("dpm/gC", 16, False, MUTED), ("Ngoài khoảng: không đưa vào chưng cất", 16, False, INK)])
    box(s, 6.75, 1.55, 6.05, 4.5, WHITE)
    box(s, 6.75, 1.55, 0.08, 4.5, GREEN)
    text(s, 7.1, 1.8, 5.4, 0.35, [("Giới hạn 2  ·  Khi chưng cất", 15, True, GREEN)])
    text(s, 7.1, 2.3, 5.4, 0.35, [("Nhiệt độ đỉnh", 16, False, MUTED)])
    text(s, 7.1, 2.7, 5.4, 0.65, [("107–110 °C", 32, True, NAVY)])
    text(s, 7.1, 3.5, 5.4, 0.9, [("t-Cinnamic Aldehyde", 18, True, NAVY), ("hàm lượng trên 99%", 20, True, NAVY)])
    text(s, 7.1, 4.6, 5.4, 0.7, [("Thiếu một điều kiện: không đi tiếp", 16, False, INK)])
    notes(s, "Giới hạn thứ nhất là C14 từ 13,02 đến 14,39. Giới hạn thứ hai là nhiệt độ đỉnh từ 107 đến 110 độ và hàm lượng t-Cinnamic Aldehyde trên 99 phần trăm. Cả hai phải đúng.\n\n~25 giây. Tổng 1:45.")

    # 6 máy so
    s = blank(prs)
    heading(s, 6, "Phần giám sát: máy so với ngưỡng")
    rules(s, [
        "Người dùng không được tự gõ chữ đạt",
        "Lô mới nhập bị giữ, chưa được xuất",
        "Phòng thí nghiệm ghi số, an toàn thực phẩm ký",
        "Lô lệch vừa cảnh báo vừa mở phiếu xử lý",
    ])
    notes(s, "Ngưỡng nằm trong chương trình. Thủ kho không tự kết luận đạt. Chỉ phòng thí nghiệm ghi số và chỉ an toàn thực phẩm cho lô đi. Lệch thì có phiếu xử lý.\n\n~20 giây. Tổng 2:05.")

    # 7 nối hai phần
    s = blank(prs)
    heading(s, 7, "Hai phần dùng chung mã lô")
    steps = ["Nhập quế", "Đo C14", "Được ký", "Giữ chỗ", "Chưng cất", "Thành phẩm"]
    for i, name in enumerate(steps):
        x = 0.45 + i * 2.15
        box(s, x, 1.7, 2.0, 1.15, WHITE)
        box(s, x, 1.7, 2.0, 0.07, GREEN)
        text(s, x + 0.08, 1.9, 1.84, 0.8, [(name, 16, True, NAVY)], align=PP_ALIGN.CENTER, anchor="ctr")
    text(s, 0.55, 3.15, 12.2, 0.9, [
        ("Đi xuôi: lô nguyên liệu vào mẻ nào, ra thành phẩm nào.", 20, False, INK),
        ("Đi ngược: thành phẩm làm từ những lô nào.", 20, False, INK),
    ])
    box(s, 0.48, 4.3, 12.35, 1.9, SOFT)
    text(s, 0.75, 4.5, 11.8, 0.4, [("Vì sao phải nối", 14, True, GREEN)])
    text(s, 0.75, 5.0, 11.8, 0.9, [("Kho mà không có kết quả đo thì không biết lô có được dùng. Đo mà không gắn vào lô thì không trừ được tồn và không truy được hàng.", 20, False, INK)])
    notes(s, "Mã lô là chỗ kho và giám sát gặp nhau. Từ nguyên liệu đi sang thành phẩm, và đi ngược lại. Tách hai phần ra thì truy xuất lại thành việc ghép giấy.\n\n~20 giây. Tổng 2:25.")

    # 8 phân quyền IT
    s = blank(prs)
    heading(s, 8, "Quyền kiểm trên máy chủ")
    rows = [
        ("Thủ kho", "Nhập, xuất, xem tồn. Không tự cho lô đạt."),
        ("Phòng thí nghiệm", "Ghi số đo và gửi chờ ký."),
        ("An toàn thực phẩm", "Cho lô đi hoặc từ chối. Đóng phiếu xử lý."),
        ("Kỹ thuật", "Ghi nhiệt độ, áp suất của mẻ."),
        ("Quản lý nhà máy", "Duyệt lệnh, hệ thống mới giữ chỗ."),
        ("Quản trị", "Tạo và khóa tài khoản. Không có trang tự đăng ký."),
    ]
    for i, (role, job) in enumerate(rows):
        y = 1.48 + i * 0.82
        box(s, 0.48, y, 12.35, 0.74, WHITE)
        text(s, 0.7, y, 3.3, 0.74, [(role, 16, True, GREEN)], anchor="ctr")
        text(s, 4.1, y, 8.4, 0.74, [(job, 16, False, INK)], anchor="ctr")
    notes(s, "Sáu vai trò đăng nhập bằng mật khẩu đã băm, phiên là JWT. Ẩn nút chưa đủ. Gọi thẳng đường dẫn không được phép thì máy chủ từ chối. Quản trị tạo tài khoản, không có trang tự đăng ký.\n\n~20 giây. Tổng 2:45.")

    # 9 công nghệ
    s = blank(prs)
    heading(s, 9, "Công nghệ đã dùng")
    tech = [
        ("Giao diện", "React, TypeScript", "Một trang web, tiếng Việt, menu theo vai trò"),
        ("Máy chủ", "FastAPI, Python", "Nhận yêu cầu, so ngưỡng, kiểm quyền"),
        ("Dữ liệu", "SQLAlchemy", "Một mô hình bảng cho hai hệ quản trị"),
        ("Phiên đăng nhập", "JWT, bcrypt", "Mật khẩu không lưu dạng đọc được"),
        ("Kiểm thử", "pytest", "46 lần đạt, ghi ngày 18/07/2026"),
    ]
    for i, (part, tool, job) in enumerate(tech):
        y = 1.48 + i * 0.95
        box(s, 0.48, y, 12.35, 0.85, WHITE)
        text(s, 0.7, y, 2.4, 0.85, [(part, 16, True, GREEN)], anchor="ctr")
        text(s, 3.15, y, 3.2, 0.85, [(tool, 18, True, NAVY)], anchor="ctr")
        text(s, 6.5, y, 6.1, 0.85, [(job, 16, False, INK)], anchor="ctr")
    notes(s, "Giao diện viết bằng React và TypeScript. Máy chủ viết bằng FastAPI. Bảng dữ liệu dùng SQLAlchemy, chạy được cả lúc lập trình và lúc demo. Đăng nhập dùng JWT. Bộ kiểm thử là pytest.\n\n~20 giây. Tổng 3:05.")

    # 10 dữ liệu
    s = blank(prs)
    heading(s, 10, "Dữ liệu và giao dịch")
    rules(s, [
        "Lô, phiếu, mẻ và kết quả đo trỏ về cùng mã lô",
        "Nhật ký chỉ thêm, không sửa và không xóa",
        "Giữ chỗ và duyệt lệnh ghi cùng một lần",
        "SQLite khi lập trình, PostgreSQL khi demo để khóa hai lệnh",
    ])
    notes(s, "Lúc lập trình và kiểm thử dùng SQLite. Lúc demo dùng PostgreSQL 16 vì cần khóa dòng khi hai người duyệt cùng một lượng hàng. Thiếu hàng thì giao dịch hủy hết, không để vài dòng đã giữ.\n\n~20 giây. Tổng 3:25.")

    # 11 cơ sở dữ liệu
    s = blank(prs)
    heading(s, 11, "Cơ sở dữ liệu đã thiết kế")
    groups = [
        ("Lô hàng", "Trung tâm. Thuộc vật tư và kho. Lượng ghi là đang có, chưa trừ phần đã hứa."),
        ("Phiếu, lệnh", "Nhập tăng, xuất giảm theo mẻ. Lệnh nối lô nguyên liệu với lô thành phẩm."),
        ("Kết quả đo", "Số đo và quyết định cho đi lưu riêng. Lịch sử trạng thái chỉ được thêm."),
        ("Một cấu trúc", "SQLite và PostgreSQL 16 dùng chung bảng. Mã NVL, PN, SX, TP."),
    ]
    for i, (name, body) in enumerate(groups):
        y = 1.5 + i * 1.2
        box(s, 0.48, y, 12.35, 1.05, WHITE)
        text(s, 0.7, y, 2.7, 1.05, [(name, 16, True, GREEN)], anchor="ctr")
        text(s, 3.5, y, 9.0, 1.05, [(body, 16, False, INK)], anchor="ctr")
    notes(s, "Cơ sở dữ liệu lấy lô làm trung tâm. Phiếu kho và lệnh sản xuất nối vào lô. Kết quả đo và quyết định cho đi lưu riêng, vì lô đạt chỉ số vẫn có thể chưa được cho dùng. Cùng một bộ bảng chạy trên SQLite khi lập trình và trên PostgreSQL 16 khi demo.\n\n~20 giây. Tổng 3:45.")

    # 12 một đường
    s = blank(prs)
    heading(s, 12, "Một lô đi hết hai phần")
    flow = ["Nhập", "Giữ lô", "Đo C14", "Ký", "Giữ chỗ", "Chưng cất", "Đo lần 2", "Thành phẩm"]
    for i, name in enumerate(flow):
        col, row = i % 4, i // 4
        x = 0.5 + col * 3.2
        y = 1.7 + row * 1.7
        box(s, x, y, 3.0, 1.4, WHITE)
        box(s, x, y, 3.0, 0.08, GREEN)
        text(s, x + 0.15, y + 0.25, 2.7, 0.4, [(f"{i + 1:02d}", 14, True, GREEN)])
        text(s, x + 0.15, y + 0.65, 2.7, 0.5, [(name, 22, True, NAVY)])
    notes(s, "Một đường demo đi từ nhập tinh dầu quế, giữ lô, đo C14, được ký, giữ chỗ, chưng cất, đo nhiệt và hàm lượng, rồi ra thành phẩm. Đó là cả phần kho và phần giám sát trên cùng một mã lô.\n\n~20 giây. Tổng 4:05.")

    # 13 làm thêm
    s = blank(prs)
    heading(s, 13, "Làm thêm để hai phần khép kín")
    extra = [
        ("Phiếu xử lý", "Sai lệch phải đi hết tìm nguyên nhân, làm việc và kiểm lại."),
        ("Hồ sơ lô", "Một trang cho mỗi mã, mở bằng mã quét, thử thu hồi không sửa tồn."),
        ("Nộp kết quả đo", "Nhận cả tệp hoặc bỏ cả tệp. Nộp lại cùng tệp thì bị chặn."),
        ("Trợ lý", "Chỉ trả lời từ số liệu người đang xem. Không cho lô đi."),
    ]
    for i, (name, body) in enumerate(extra):
        y = 1.5 + i * 1.2
        box(s, 0.48, y, 12.35, 1.05, WHITE)
        text(s, 0.7, y, 2.8, 1.05, [(name, 16, True, GREEN)], anchor="ctr")
        text(s, 3.6, y, 8.9, 1.05, [(body, 16, False, INK)], anchor="ctr")
    notes(s, "Bốn việc này không thay phần kho và phần giám sát. Phiếu xử lý cho chỗ lệch. Hồ sơ lô và thử thu hồi cho truy xuất. Nộp tệp kết quả đo và trợ lý chỉ để tra cứu.\n\n~15 giây. Tổng 4:20.")

    # 14 chưa
    s = blank(prs)
    heading(s, 14, "Chưa thay hồ sơ đang dùng")
    later = [
        "Chưa có biên bản nghiệm thu ký tại xưởng",
        "Nhà máy chưa xác nhận phần mềm để dùng khi đánh giá",
        "Chưa đọc đúng tệp do máy đo tại phòng thí nghiệm xuất ra",
        "Chưa đo được số phút tiết kiệm so với sổ giấy",
    ]
    for i, line in enumerate(later):
        y = 1.7 + i * 1.15
        box(s, 0.48, y, 0.1, 0.85, GOLD)
        text(s, 0.85, y, 11.8, 0.85, [(line, 22, False, INK)], anchor="ctr")
    notes(s, "Bản này chạy để bảo vệ và để kiểm thử. Chưa phải hồ sơ chính của kỳ chứng nhận. Em không kết luận tiết kiệm bao nhiêu phần trăm thời gian.\n\n~15 giây. Tổng 4:35.")

    # 15 kết
    s = blank(prs)
    heading(s, 15, "Kết luận")
    text(s, 0.55, 1.5, 5.8, 0.4, [("Đã xây được", 14, True, GREEN)])
    for i, line in enumerate((
        "Kho theo lô: nhập, tồn, xuất, giữ chỗ",
        "Giám sát hai giới hạn, máy so ngưỡng",
        "Quyền, dữ liệu và 46 lần kiểm thử",
    )):
        text(s, 0.55, 2.1 + i * 0.85, 5.7, 0.7, [(line, 18, False, INK)])
    box(s, 6.55, 1.6, 0.015, 3.15, LINE)
    text(s, 6.9, 1.5, 5.8, 0.4, [("Còn để sau", 14, True, AMBER)])
    for i, line in enumerate((
        "Nghiệm thu tại xưởng",
        "Xác nhận phần mềm của nhà máy",
        "Đọc tệp đúng máy đo",
    )):
        text(s, 6.9, 2.1 + i * 0.85, 5.7, 0.7, [(line, 18, False, INK)])
    box(s, 0.48, 5.2, 12.35, 1.4, NAVY)
    text(s, 0.75, 5.4, 11.8, 0.3, [("PHẦN TIẾP THEO", 12, True, GOLD)])
    text(s, 0.75, 5.8, 11.8, 0.55, [("Em xin demo một lô, từ nhập kho đến đo hai giới hạn.", 22, True, WHITE)])
    notes(s, "Đề tài đã có phần quản lý kho và phần giám sát giới hạn trên cùng một chương trình, có phân quyền và có kiểm thử. Em xin chuyển sang demo.\n\n~20 giây. Dừng quanh phút thứ 5.")

    # 16 cảm ơn
    s = blank(prs, ornament=False)
    s.background.fill.fore_color.rgb = NAVY
    box(s, 0, 0, 0.12, H, GREEN)
    text(s, 0.7, 0.5, 12.0, 0.3, [("KHÓA LUẬN TỐT NGHIỆP  ·  KHOA CÔNG NGHỆ THÔNG TIN", 13, True, GOLD)])
    text(s, 0.7, 1.05, 12.0, 0.9, [("Em xin cảm ơn", 44, True, WHITE)])
    box(s, 0.7, 2.15, 1.7, 0.035, GOLD)
    thanks = (
        ("Hội đồng", "Đã lắng nghe em trình bày"),
        ("Người hướng dẫn", GVHD),
        ("Nhà máy", "Oxeyns Long An"),
    )
    for i, (name, sub) in enumerate(thanks):
        x = 0.7 + i * 4.1
        box(s, x, 2.55, 3.85, 1.7, NAVY_2)
        box(s, x, 2.55, 3.85, 0.07, GREEN)
        text(s, x + 0.25, 2.8, 3.35, 0.4, [(name, 14, True, GOLD)])
        text(s, x + 0.25, 3.3, 3.35, 0.7, [(sub, 18, True, WHITE)])
    box(s, 0, 5.85, W, 1.65, RGBColor(0x0C, 0x16, 0x26))
    box(s, 0, 5.85, W, 0.015, GREEN)
    text(s, 0.7, 6.15, 12.0, 1.05, [
        (f"{HO_TEN}    ·    {MSSV}", 18, True, WHITE),
        ("Em xin sẵn sàng trả lời câu hỏi của hội đồng.", 18, False, RGBColor(0xD5, 0xDE, 0xE8)),
    ])
    notes(s, "Em xin cảm ơn hội đồng, cảm ơn cô hướng dẫn và Oxeyns Long An. Em xin sẵn sàng trả lời câu hỏi.\n\nĐể ở cuối, sau demo và phần hỏi đáp.")

    out = r"c:\Users\nam\Desktop\BC_TTTN\plan\Bao-ve-5-phut.pptx"
    prs.save(out)
    return out


if __name__ == "__main__":
    print(build())
