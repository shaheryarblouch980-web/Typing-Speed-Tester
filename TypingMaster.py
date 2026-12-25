import random
import time
from flask import Flask, jsonify, request, render_template_string

app = Flask(__name__)

SENTENCES = [
    "Python coding is fun",
    "Practice every day and you will type faster",
    "Artificial intelligence is changing the world",
    "A good programmer reads the error message first",
    "Small steps every day lead to big results",
]
test = {"text": "", "start": 0}

PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Type Race</title>
<style>
  body{margin:0;background:#1b1f5e;color:#fff;font-family:'Trebuchet MS',Verdana,sans-serif}
  main{max-width:720px;margin:auto;padding:24px}
  h1{font-size:44px;margin:8px 0;color:#ffd23f}
  svg{width:100%;height:auto;display:block}
  .box{background:#fff;color:#1b1f5e;border-radius:22px;padding:22px;margin:18px 0}
  #text{font-size:24px;font-weight:bold;user-select:none}
  textarea{width:100%;box-sizing:border-box;font:20px inherit;padding:12px;border:3px solid #2ec4b6;border-radius:12px}
  button{background:#ff4f8b;color:#fff;border:0;border-radius:30px;padding:13px 28px;font-size:18px;cursor:pointer;margin:10px 6px 0 0}
  button:disabled{opacity:.4;cursor:default}
  .stats{display:flex;gap:12px}
  .stats div{flex:1;background:#2ec4b6;color:#1b1f5e;border-radius:14px;padding:12px;text-align:center}
  .stats b{display:block;font-size:30px}
  #pic{font-size:110px;text-align:center}
  footer{text-align:center;color:#ffd23f;font-weight:bold;padding:12px}
</style>
</head>
<body>
<main>
  <h1>Type Race</h1>
  <p>Press Start, type the sentence, then press Enter.</p>

  <svg viewBox="0 0 700 190" role="img" aria-label="Sun, road and racing car">
    <rect width="700" height="190" rx="22" fill="#2ec4b6"/>
    <circle cx="600" cy="50" r="30" fill="#ffd23f"/>
    <path d="M0 140 Q180 60 360 140 T700 120 V190 H0Z" fill="#168f86"/>
    <rect y="145" width="700" height="45" fill="#333852"/>
    <path d="M10 168H690" stroke="#fff" stroke-width="5" stroke-dasharray="35 25"/>
    <path d="M190 150V125L235 118L265 90H340L378 120L420 128V150Z" fill="#ff4f8b"/>
    <path d="M270 97H300V118H248ZM310 97H336L362 118H310Z" fill="#fff"/>
    <g fill="#1b1f5e" stroke="#fff" stroke-width="6"><circle cx="235" cy="152" r="18"/><circle cx="375" cy="152" r="18"/></g>
  </svg>

  <div class="box">
    <p id="text">Your sentence will appear here.</p>
    <textarea id="typed" rows="3" disabled placeholder="Type here" onpaste="return false"></textarea>
    <button id="start">Start test</button>
    <button id="done" disabled>Finish</button>
  </div>

  <div class="box" id="result" hidden>
    <div id="pic"></div>
    <h2 id="msg" style="text-align:center"></h2>
    <div class="stats">
      <div><b id="wpm"></b>WPM</div>
      <div><b id="acc"></b>Accuracy</div>
      <div><b id="sec"></b>Seconds</div>
    </div>
  </div>
  <p>Best speed this session: <b id="best">0</b> WPM</p>
</main>
<footer>M.Shaheryar, Creator of App</footer>

<script>
const $ = id => document.getElementById(id);
let best = 0;

$('start').onclick = async () => {
  const data = await (await fetch('/start', {method:'POST'})).json();
  $('text').textContent = data.text;
  $('typed').value = '';
  $('typed').disabled = $('done').disabled = false;
  $('result').hidden = true;
  $('typed').focus();
};

async function finish(){
  if ($('done').disabled || !$('typed').value.trim()) return;
  $('done').disabled = $('typed').disabled = true;
  const r = await (await fetch('/finish', {
    method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({typed:$('typed').value})
  })).json();
  $('pic').textContent = r.picture;
  $('msg').textContent = r.message;
  $('wpm').textContent = r.wpm;
  $('acc').textContent = r.accuracy + '%';
  $('sec').textContent = r.seconds;
  $('result').hidden = false;
  if (r.accuracy >= 80) best = Math.max(best, r.wpm);
  $('best').textContent = best;
}
$('done').onclick = finish;
$('typed').onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); finish(); } };
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(PAGE)

@app.route("/start", methods=["POST"])
def start():
    test["text"] = random.choice(SENTENCES)
    test["start"] = time.time()          # your t1
    return jsonify(text=test["text"])

@app.route("/finish", methods=["POST"])
def finish():
    seconds = max(time.time() - test["start"], 0.1)   # your t2 - t1
    typed = request.json["typed"].strip()
    wpm = round(len(typed.split()) / seconds * 60)    # your WPM formula

    target = test["text"]
    correct = sum(a == b for a, b in zip(typed, target))
    accuracy = round(correct / max(len(target), len(typed)) * 100)

    if accuracy < 80:
        picture, message = "🎯", "Slow down a little and focus on correct letters."
    elif wpm < 20:
        picture, message = "🐢", "Turtle speed. Keep practising!"
    elif wpm < 40:
        picture, message = "🚲", "Bicycle speed. Good going!"
    elif wpm < 60:
        picture, message = "🚗", "Car speed. Very good!"
    else:
        picture, message = "🚀", "Rocket speed. Excellent!"

    return jsonify(wpm=wpm, accuracy=accuracy, seconds=round(seconds, 1),
                   picture=picture, message=message)

if __name__ == "__main__":
    app.run(debug=True)