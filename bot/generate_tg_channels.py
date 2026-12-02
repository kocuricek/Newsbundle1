"""
Генератор XLSX-файла с таблицей Telegram-каналов для мониторинга дублирования новостей.

Запуск:
    python generate_tg_channels.py

На выходе: telegram_channels.xlsx
"""

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

from telegram_channels_data import TELEGRAM_CHANNELS, HIGH_PRIORITY_CHANNELS

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Telegram-каналы"

# Стили
header_font = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
cell_font = Font(name="Calibri", size=10)
cell_align = Alignment(vertical="top", wrap_text=True)
priority_fill = PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid")
thin_border = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

# Заголовки
headers = ["№", "Название канала", "Username", "Категория", "Приоритет", "Описание"]
col_widths = [6, 30, 22, 16, 12, 50]

for col_idx, (header, width) in enumerate(zip(headers, col_widths), 1):
    cell = ws.cell(row=1, column=col_idx, value=header)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = header_align
    cell.border = thin_border
    ws.column_dimensions[get_column_letter(col_idx)].width = width

# Заполняем таблицу
for idx, (name, username, cat, desc) in enumerate(TELEGRAM_CHANNELS, 1):
    row = idx + 1
    is_priority = username in HIGH_PRIORITY_CHANNELS

    ws.cell(row=row, column=1, value=idx).font = cell_font
    ws.cell(row=row, column=1).alignment = Alignment(horizontal="center", vertical="top")
    ws.cell(row=row, column=2, value=name).font = cell_font
    ws.cell(row=row, column=2).alignment = cell_align
    ws.cell(row=row, column=3, value=f"@{username}").font = Font(name="Calibri", size=9, color="0563C1")
    ws.cell(row=row, column=3).alignment = cell_align
    ws.cell(row=row, column=4, value=cat).font = cell_font
    ws.cell(row=row, column=4).alignment = Alignment(horizontal="center", vertical="top", wrap_text=True)
    ws.cell(row=row, column=5, value="ВЫСОКИЙ" if is_priority else "обычный").font = cell_font
    ws.cell(row=row, column=5).alignment = Alignment(horizontal="center", vertical="top")
    ws.cell(row=row, column=6, value=desc).font = cell_font
    ws.cell(row=row, column=6).alignment = cell_align

    # Выделяем приоритетные каналы цветом
    if is_priority:
        for col in range(1, 7):
            ws.cell(row=row, column=col).fill = priority_fill

    # Границы
    for col in range(1, 7):
        ws.cell(row=row, column=col).border = thin_border

# Фильтр
ws.auto_filter.ref = f"A1:F{len(TELEGRAM_CHANNELS) + 1}"

# Закрепление первой строки
ws.freeze_panes = "A2"

# Сохраняем
output_path = "telegram_channels.xlsx"
wb.save(output_path)
print(f"✅ Файл сохранён: {output_path}")
print(f"   Всего записей: {len(TELEGRAM_CHANNELS)}")
print(f"   Приоритетных (выделены жёлтым): {len(HIGH_PRIORITY_CHANNELS)}")
print(f"   Столбцы: №, Название канала, Username, Категория, Приоритет, Описание")
print(f"   Включён фильтр по столбцам, строка заголовка закреплена")