from flask import Flask, request, send_file, render_template_string, abort
import qrcode, io

# Flask automatically serves the "static" folder next to this file at /static/...
app = Flask(__name__)

MAX_LEN = 500  # longest link allowed

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>QR Code Generator</title>
<link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body data-max-len="{{ max_len }}">
  <main class="card">
    <h1>QR Code Generator</h1>
    <p class="sub">Paste a link and get a QR code you can download.</p>

    <form id="form" method="post" novalidate>
      <label for="url">Link</label>
      <div class="field">
        <input id="url" name="url" type="url" value="{{ url }}"
               placeholder="https://example.com" autocomplete="off" required>
        <button class="btn" type="submit">Generate</button>
      </div>
      <p id="error" class="error {{ '' if error else 'hidden' }}" role="alert">{{ error or '' }}</p>
    </form>

    <section id="result" class="result {{ '' if (url and not error) else 'hidden' }}">
      <div class="qr-frame">
        <img id="qr" alt="QR code for your link"
             {% if url and not error %}src="/qr?url={{ url|urlencode }}"{% endif %}>
      </div>
      <p id="shown" class="shown-link">{{ url if not error else '' }}</p>
      <div class="actions">
        <a id="download" class="btn" download="qr.png"
           {% if url and not error %}href="/qr?url={{ url|urlencode }}"{% endif %}>Download PNG</a>
        <button id="copy" class="btn ghost" type="button">Copy link</button>
        <button id="clear" class="btn ghost" type="button">Clear</button>
      </div>
    </section>
  </main>

<script src="{{ url_for('static', filename='script.js') }}"></script>
</body>
</html>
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
    return render_template_string(PAGE, url=url, error=error, max_len=MAX_LEN)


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