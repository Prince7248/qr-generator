var MAX_LEN = parseInt(document.body.dataset.maxLen, 10) || 500;

var form = document.getElementById("form");
var input = document.getElementById("url");
var errorBox = document.getElementById("error");
var result = document.getElementById("result");
var img = document.getElementById("qr");
var shown = document.getElementById("shown");
var download = document.getElementById("download");
var copyBtn = document.getElementById("copy");
var clearBtn = document.getElementById("clear");

function showError(msg) {
  errorBox.textContent = msg;
  errorBox.classList.remove("hidden");
  result.classList.add("hidden");
}

function checkUrl(value) {
  if (!/^https?:\/\//i.test(value)) return "Link must start with http:// or https://";
  if (value.length > MAX_LEN) return "Link is too long (max " + MAX_LEN + " characters)";
  return "";
}

form.addEventListener("submit", function (e) {
  e.preventDefault();
  var value = input.value.trim();
  var problem = checkUrl(value);
  if (problem) { showError(problem); return; }

  errorBox.classList.add("hidden");
  var src = "/qr?url=" + encodeURIComponent(value);
  img.classList.add("loading");
  img.onload = function () { img.classList.remove("loading"); };
  img.src = src;
  download.href = src;
  shown.textContent = value;
  result.classList.remove("hidden");
});

copyBtn.addEventListener("click", function () {
  var text = input.value.trim();
  if (!navigator.clipboard) return;
  navigator.clipboard.writeText(text).then(function () {
    copyBtn.textContent = "Copied";
    setTimeout(function () { copyBtn.textContent = "Copy link"; }, 1500);
  });
});

clearBtn.addEventListener("click", function () {
  input.value = "";
  errorBox.classList.add("hidden");
  result.classList.add("hidden");
  input.focus();
});