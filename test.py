# from datetime import datetime
import datetime

# now = datetime.today().strftime("%Y-%m-%d %H:%M")
# now = datetime.today().day
# print(now)


# today = datetime.datetime.today()
# four_days_later = today + datetime.timedelta(days=60)
#
# print(four_days_later.strftime("%Y-%m-%d %H:%M"))




import base64
from re import split

#
# text = {
#     'key': '1',
#     'key2': '2'
# }
# encoded = base64.b64encode(str(text).encode("utf-8"))
# print(encoded)

# decoded = base64.b64decode("").decode("utf-8")
# print(decoded)

# print(split(" ", '1 kun'))
#
# import cv2
# from pyzbar.pyzbar import decode
# import numpy as np
#
# cap = cv2.VideoCapture(0)
#
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break
#
#     qr_found = False  # QR topilganini tekshirish uchun flag
#
#     for obj in decode(frame):
#         qr_data = obj.data.decode("utf-8")
#         decoded = base64.b64decode(qr_data).decode("utf-8")
#         print(decoded)
#         # print("QR Data:", qr_data)
#         qr_found = True  # QR topildi
#
#         # QR ni rectangle bilan belgilash
#         points = obj.polygon
#         if len(points) > 4:
#             hull = cv2.convexHull(np.array([point for point in points], dtype=np.float32))
#             points = hull
#         pts = np.array([point for point in points], dtype=np.int32)
#         cv2.polylines(frame, [pts], True, (255,0,0), 3)
#
#     cv2.imshow("QR Scanner", frame)
#
#     if qr_found:  # agar QR topilgan bo‘lsa loopni to‘xtat
#         print("QR code o‘qildi, kamera o‘chiriladi...")
#         break
#
#     if cv2.waitKey(1) & 0xFF == ord("q"):
#         break
#
# cap.release()
# cv2.destroyAllWindows()



from pyzxing import BarCodeReader

# reader = BarCodeReader()
# result = reader.decode("temp/img.png")
#
# for r in result:
#     if r["format"] == "QR_CODE":
#         print(r["parsed"])

today = datetime.datetime
print(today)