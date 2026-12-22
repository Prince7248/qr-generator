from flask import Flask, request, send_file, render_template_string, abort
from PIL import Image, ImageDraw, ImageFont
import qrcode, io

# Flask automatically serves the "static" folder next to this file at /static/...
app = Flask(__name__)

MAX_LEN = 500  # longest link allowed
CATEGORIES = ["OPD", "IPD"]
MESSAGE = "Scan this for sharing your feedback"
HOSPITAL = "Green City Hospital"
HOSPITAL_COLOR = "#1b7a4f"  # green, used on the page and on the QR image

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ hospital }} Feedback QR</title>
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
<style>
  body { margin:0; min-height:100vh; display:flex; justify-content:center; align-items:center;
         background:#eaf4ee; font-family:system-ui, sans-serif; color:#14342a; }
  .card { box-sizing:border-box; width:min(92vw, 520px); margin:24px auto; padding:28px;
          background:#fff; border-radius:12px; border-top:8px solid #1b7a4f; text-align:center;
          box-shadow:0 10px 30px rgba(20,52,42,.12); }
  .hospital { margin:0; font-size:1.7rem; font-weight:800; color:{{ hospital_color }}; }
  h1 { margin:6px 0; font-size:1.3rem; }
  label { display:block; margin:14px 0 6px; font-weight:600; }
  .field { display:flex; gap:8px; justify-content:center; }
  select, input { padding:10px; font-size:1rem; border:1px solid #9bbcab; border-radius:8px;
                  background:#fff; color:#14342a; }
  select { width:200px; text-align:center; text-align-last:center; font-weight:700; }
  input { flex:1; min-width:0; }
  input:focus, select:focus { outline:3px solid #8fd1ae; border-color:#1b7a4f; }
  .btn { padding:10px 16px; border:1px solid #1b7a4f; border-radius:8px; background:#1b7a4f;
         color:#fff; font-size:1rem; text-decoration:none; cursor:pointer; }
  .btn:hover { background:#14603e; color:#fff; }
  .btn.ghost { background:#fff; color:#1b7a4f; }
  .btn.ghost:hover { background:#eaf4ee; }
  .actions { display:flex; flex-wrap:wrap; gap:8px; justify-content:center; }
  .qr-frame { margin-top:20px; padding:12px; border:2px dashed #9bbcab; border-radius:12px; }
  .shown-link { overflow-wrap:anywhere; }
  .error { color:#b3261e; }
</style>
</head>
<body>
  <main class="card">
    <p class="hospital">{{ hospital }}</p>
    <h1>Feedback QR Code</h1>
    <p class="sub">Choose OPD or IPD, paste the link and generate.</p>

    <form id="form" method="post">
      <label for="category">Category</label>
      <div class="field">
        <select id="category" name="category">
          {% for c in categories %}
          <option value="{{ c }}" {{ 'selected' if c == category }}>{{ c }}</option>
          {% endfor %}
        </select>
      </div>
      <label for="url">Link</label>
      <div class="field">
        <input id="url" name="url" type="url" value="{{ url }}" maxlength="{{ max_len }}"
               placeholder="https://example.com" autocomplete="off" required>
        <button class="btn" type="submit">Generate</button>
      </div>
      {% if error %}<p class="error" role="alert">{{ error }}</p>{% endif %}
    </form>

    {% if url and not error %}
    {% set src = url_for('qr', url=url, category=category) %}
    <section class="result">
      <div class="qr-frame">
        <img src="{{ src }}" style="max-width:100%"
             alt="{{ category }} feedback QR code, {{ hospital }}">
      </div>
      <p class="shown-link">{{ url }}</p>
      <div class="actions">
        <a class="btn" href="{{ src }}" download="qr-{{ category|lower }}.png">Download PNG</a>
        <button id="copy" class="btn ghost" type="button">Copy link</button>
        <a class="btn ghost" href="{{ url_for('home') }}">Clear</a>
      </div>
    </section>
    {% endif %}
  </main>

<script>
  const form = document.getElementById("form");
  // Changing OPD/IPD updates the QR label straight away
  document.getElementById("category").addEventListener("change", () => {
    if (document.getElementById("url").value) form.requestSubmit();
  });
  const copy = document.getElementById("copy");
  if (copy) copy.addEventListener("click", async () => {
    await navigator.clipboard.writeText({{ url|tojson }});
    copy.textContent = "Copied";
  });
</script>
</body>
</html>
"""


def check_url(url):
    if not url.startswith(("http://", "https://")):
        return "Link must start with http:// or https://"
    if len(url) > MAX_LEN:
        return f"Link is too long (max {MAX_LEN} characters)"
    return None


def get_category(value):
    return value if value in CATEGORIES else CATEGORIES[0]


def make_card(url, category):
    """QR code with the category on top, message and hospital name below."""
    code = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,
                         box_size=10, border=4)
    code.add_data(url)
    code.make(fit=True)
    qr_img = code.make_image().get_image().convert("RGB")

    width = max(qr_img.width, 440)
    top, bottom = 70, 90
    card = Image.new("RGB", (width, top + qr_img.height + bottom), "white")
    card.paste(qr_img, ((width - qr_img.width) // 2, top))

    draw = ImageDraw.Draw(card)

    def center(text, y, size, color="black"):
        font = ImageFont.load_default(size=size)  # needs Pillow 10.1+
        draw.text((width / 2, y), text, font=font, fill=color, anchor="mm")

    # Title: each word in its own color
    title = [("Feedback ", "#d93025"), ("QR ", "#0b5ed7"), ("Code", "#8e24aa")]
    font = ImageFont.load_default(size=32)
    x = (width - sum(draw.textlength(word, font=font) for word, _ in title)) / 2
    for word, color in title:
        draw.text((x, 36), word, font=font, fill=color, anchor="lm")
        x += draw.textlength(word, font=font)

    center(category, 88, 44, "black")    # OPD or IPD stays black
    center(MESSAGE, top + qr_img.height + 20, 20)
    center(HOSPITAL, top + qr_img.height + 58, 28, HOSPITAL_COLOR)
    return card


@app.route("/", methods=["GET", "POST"])
def home():
    url = request.form.get("url", "").strip()
    category = get_category(request.form.get("category"))
    error = check_url(url) if url else None
    return render_template_string(PAGE, url=url, error=error, category=category,
                                  categories=CATEGORIES, hospital=HOSPITAL,
                                  hospital_color=HOSPITAL_COLOR, max_len=MAX_LEN)


@app.route("/qr")
def qr():
    url = request.args.get("url", "").strip()
    if check_url(url):
        abort(400)
    buf = io.BytesIO()
    make_card(url, get_category(request.args.get("category"))).save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")


if __name__ == "__main__":
    app.run()  # no debug=True