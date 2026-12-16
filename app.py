from flask import Flask, request, send_file, render_template_string, abort
import qrcode, io

app = Flask(__name__)

MAX_LEN = 500  # longest link allowed

PAGE = """
<h2>QR Code Generator</h2>
<form method="post">
  <input name="url" value="{{ url }}" placeholder="https://..." size="50" required>
  <button>Generate</button>
</form>
{% if error %}<p style="color:red">{{ error }}</p>{% endif %}
{% if url and not error %}
  <img src="/qr?url={{ url|urlencode }}" width="300"><br>
  <a href="/qr?url={{ url|urlencode }}" download="qr.png">Download PNG</a>
{% endif %}
"""

def check_url(url):
    if not url.startswith(("http://", "https://")):
        return "Link must start with http:// or https://"
    if len(url) > MAX_LEN:
        return f"Link is too long (max {MAX_LEN} characters)"
    return None

@app.route("/", methods=["GET", "POST"])
def home():
    url = request.form.get("url", "").strip()
    error = check_url(url) if url else None
    return render_template_string(PAGE, url=url, error=error)

@app.route("/qr")
def qr():
    url = request.args.get("url", "").strip()
    if check_url(url):
        abort(400)
    code = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,
                         box_size=10, border=4)
    code.add_data(url)
    code.make(fit=True)
    buf = io.BytesIO()
    code.make_image().save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")

if __name__ == "__main__":
    app.run()  # no debug=True