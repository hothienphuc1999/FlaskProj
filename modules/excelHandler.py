import pandas as pd
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.styles import Font, Border, Side, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import FormulaRule
import os
import modules.utilHandler as u


# load all lop
# load all danh_muc
def create_data_frame(class_list, data_table):
    data = []
    n_day = 2
    n_class = 0
    for t in data_table:
        tr = []
        if (n_day > 6):
            n_day = 2
            n_class = n_class + 1
        tr.append(f"{class_list[n_class][1]}")
        tr.append(f"Thứ {n_day}")
        n_day = n_day + 1
        for id_, value in t:
            if (value is not None):
                tr.append(value)
            else:
                tr.append("")
        tr.append("")
        data.append(tr)

    columns = [
        "Lớp", "Ngày", "Chuyên cần", "Đồng phục", "Thể dục đầu giờ",
        "Lao động + vệ sinh", "Trật tự, kỷ luật", "ATGT",
        "Các vi phạm khác", "Lớp trực tuần", "Điểm cộng", "Điểm trừ"
    ]
    df = pd.DataFrame(data, columns=columns)
    return df

def export_excel_file(class_list, date_list, data_table):
    wb = Workbook()
    ws = wb.active

    df = create_data_frame(class_list, data_table)

    # Định dạng font Times New Roman
    font_tnr = Font(name="Times New Roman", size=14)

    # Tạo border mảnh quanh ô
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    ws.merge_cells('A1:L1')
    ws["A1"] = "SỔ THEO DÕI THI ĐUA"
    ws["A1"].font = Font(bold=True, name="Times New Roman", size=14)
    ws["A1"].alignment = Alignment(horizontal="center")

    ws.merge_cells('A2:L2')
    ws["A2"] = f"Tuần: {u.get_week(date_list[0], shift=-36)} (từ ngày {u.convert_date(date_list[0], format='%d/%m/%Y')} đến ngày {u.convert_date(date_list[len(date_list)-1], format='%d/%m/%Y')})"
    ws["A2"].alignment = Alignment(horizontal="center")
    ws["A2"].font = Font(bold=True, name="Times New Roman", size=14)


    cols = list(df.columns)
    ws.append(cols)

    for cell in ws[3]:
        cell.font = Font(bold=True, name="Times New Roman", size=14)
        cell.border = thin_border
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # --- Ghi dữ liệu ---
    for r in dataframe_to_rows(df, index=False, header=False):
        ws.append(r)

    # --- Gộp ô cột "Lớp" cho 5 hàng ---
    for i in range(len(class_list)):
        ws.insert_rows(i*5+9+i)
        ws.merge_cells(f'A{i*5+9+i}:K{i*5+9+i}')
        ws[f'A{i*5+9+i}'] = "Tổng điểm"
        ws[f'L{i*5+9+i}'] = f"=SUM(C{i*5+4+i}:L{i*5+8+i})"

    for i in range(len(class_list)):
        ws.merge_cells(f'A{i*5+4+i}:A{i*5+8+i}')

    # --- Căn giữa toàn bộ bảng ---
    for row in ws.iter_rows(min_row=4, max_col=12, max_row=93):
        for cell in row:
            cell.font = font_tnr
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="center", vertical="center")

    for i in range(len(class_list)):
        ws[f'A{i*5+9+i}'].font = Font(bold=True, name="Times New Roman", size=14)
        ws[f'A{i*5+9+i}'].alignment = Alignment(horizontal="right", vertical="center")

    # --- Căn chỉnh độ rộng cột ---
    widths = [8.89, 23.11, 10.11, 8.11, 8.11, 8.11, 8.11, 8.11, 8.11, 8.11, 8.11, 8.11]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[3].height = 85

    ws.merge_cells('B95:D95')
    ws["B95"] = f"TỔNG KẾT TUẦN {u.get_week(date_list[0], shift=-36)}"
    ws["B95"].font = Font(bold=True, name="Times New Roman", size=14)
    ws["B95"].alignment = Alignment(horizontal="center")
    for i, c in enumerate(class_list, start=0):
        ws[f"B{i+96}"] = c[1]
        ws[f"C{i+96}"] = f"=100+ L{i*5+9+i}"
    for row in ws.iter_rows(min_row=96, min_col=2, max_col=4, max_row=110):
        for cell in row:
            cell.font = font_tnr
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="center", vertical="center")
    for i in range(5):
        formula = f"$C{i*3+96}=MAX($C{i*3+96}:$C{i*3+98})"
        rule = FormulaRule(
            formula=[formula],
            font=Font(bold=True))
        ws.conditional_formatting.add(f"B{i*3+96}:D{i*3+98}", rule)

    documents_path = os.path.join(os.path.expanduser("~"), "Documents")
    os.makedirs(documents_path, exist_ok=True)
    file_path = os.path.join(documents_path, f"Sổ Theo Dõi Thi Đua - Tuần {u.get_week(date_list[0], shift=-36)}.xlsx")
    wb.save(file_path)  
    