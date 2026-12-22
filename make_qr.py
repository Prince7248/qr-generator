import qrcode
from PIL import Image, ImageDraw, ImageFont

# ====== CHANGE THESE SETTINGS ======
link = "https://docs.google.com/forms/d/e/1FAIpQLSfvEPznsdsRA2zgWDgCf_EVXibiPsPJlmBLKJK9xpBcczzl9w/viewform"
label = "Scan to contact Nursing Staff"   # text under the QR code
file_name = "nursing_qr.png"              # saved file name
box_size = 12                             # QR size: 10 small, 12 medium, 16 large
font_size = 28                            # text size (shrinks automatically if too wide)
qr_color = "black"                        # keep dark, e.g. "black", "darkblue", "darkgreen"
# ===================================

# 1. Make the QR code
qr = qrcode.QRCode(
    error_correction=qrcode.constants.ERROR_CORRECT_H,  # still scans if scuffed
    box_size=box_size,
    border=4,
)
qr.add_data(link)
qr.make(fit=True)
img = qr.make_image(fill_color=qr_color, back_color="white").convert("RGB")

# 2. Pick a font, and make the text smaller until it fits under the QR code
draw_test = ImageDraw.Draw(img)
size = font_size
while True:
    try:
        font = ImageFont.truetype("arial.ttf", size)
    except OSError:
        font = ImageFont.load_default()   # used if Arial is not found
        break
    left, top, right, bottom = draw_test.textbbox((0, 0), label, font=font)
    if (right - left) <= img.width - 20 or size <= 10:
        break
    size -= 2


# 3. Make a bigger white image and put the QR code on top
canvas = Image.new("RGB", (img.width, img.height + 70), "white")
canvas.paste(img, (0, 0))
draw = ImageDraw.Draw(canvas)

# 4. Write the text in the center under the QR code
left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
x = (img.width - (right - left)) // 2
draw.text((x, img.height + 10), label, font=font, fill="black")

# 5. Save the image
canvas.save(file_name)
print("Saved", file_name)