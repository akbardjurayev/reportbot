import base64
from pprint import pprint

import cv2
from PIL import Image
from pyzbar.pyzbar import decode
import numpy as np
import segno
import random
from openpyxl import Workbook
from datetime import datetime


def qr_generate(text: str):
    qrcode = segno.make_qr(base64.b64encode(text.encode("utf-8")).decode())
    qrcode.save(
        "wide_border_qrcode.png",
        scale=5,
        border=1,

    )


def qr_read(path):
    img = Image.open(path)
    decoded = decode(img)

    if not decoded:
        return None  # QR topilmadi

    return decoded[0].data.decode("utf-8")


def generate_unique_code():
    used_codes = set()
    while True:
        code = random.randint(1000, 9999)
        if code not in used_codes:
            used_codes.add(code)
            return code


def report_xlx(data, period):
    records:list = []
    for user in data:
        records.append({
                'Ism': user["name"],
                'Raqam': user["car_number"],
                'Kompanya': user["company_name"],
                'Maqsad': user["goal"],
                'ID raqam': user["pass_number"],
                'Holati': user["status"],
                'Chiqadigan/gan vaqti': user["departure_time"],
                "Kirish vaqti": user["created_at"],
            })
    pprint(records)
    wb = Workbook()
    ws = wb.active
    ws.title = "Users Report"

    ws.merge_cells("A1:K1")
    ws["A1"] = f"{period} hisobot"
    ws["A2"] = f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['G'].width = 20
    ws.column_dimensions['H'].width = 20

    headers = list(records[0].keys())
    ws.append(headers)

    for r in records:
        ws.append(list(r.values()))

    file_path = "reports/users_report.xlsx"
    wb.save(file_path)
    return file_path

