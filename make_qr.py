import qrcode
from PIL import Image, ImageDraw, ImageFont

link = "https://docs.google.com/forms/d/e/1FAIpQLSfvEPznsdsRA2zgWDgCf_EVXibiPsPJlmBLKJK9xpBcczzl9w/viewform"   # put your real link here
label = "Scan to contact Nursing Staff"

qr = qrcode.QRCode(
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=12,
    border=4,
)
qr.add_data(link)
qr.make(fit=True)
img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

try:
    font = ImageFont.truetype("arial.ttf", 28)
except OSError:
    font = ImageFont.load_default()

canvas = Image.new("RGB", (img.width, img.height + 70), "white")
canvas.paste(img, (0, 0))
draw = ImageDraw.Draw(canvas)

# center the text
left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
x = (img.width - (right - left)) // 2
draw.text((x, img.height + 10), label, font=font, fill="black")

canvas.save("nursing_qr.png")
print("Saved nursing_qr.png")