"""Small web interface for the Topic 13 OpenAI models assessment."""
import os
from flask import Flask, render_template_string, request
from src.client import complete
from src.policy import choose_model

app = Flask(__name__)

PAGE = """
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Topic 13 · OpenAI Models Lab</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0b1020;color:#e8edf8;font:16px system-ui,sans-serif}
main{max-width:900px;margin:48px auto;padding:24px}.tag{color:#8da7ff;letter-spacing:.12em;font-size:12px;font-weight:700}
h1{font-size:clamp(32px,5vw,48px);margin:10px 0}p{color:#aab6ce;line-height:1.6}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.card{background:#141c31;border:1px solid #293650;border-radius:16px;padding:22px;margin-top:20px}
label{display:block;margin:12px 0 8px;color:#c9d4e8}textarea,select{width:100%;padding:13px;border-radius:10px;border:1px solid #405071;background:#0c1426;color:white;font:inherit}
button{margin-top:16px;background:#7895ff;color:#071126;border:0;border-radius:10px;padding:12px 20px;font-weight:700;cursor:pointer}
.result{white-space:pre-wrap;background:#0a1222;border:1px solid #34415e;border-radius:10px;padding:16px;margin-top:16px;line-height:1.6}
.small{font-size:13px;color:#91a0ba}.route{color:#9ed8bd}
@media(max-width:650px){main{margin:10px auto}.grid{grid-template-columns:1fr}}
</style></head><body><main><div class="tag">HANDS-ON ASSESSMENT · TOPIC 13</div>
<h1>OpenAI Models Lab</h1><p>Explore model selection, run a prompt, and see how the implementation handles API usage. The API key stays on the server.</p>
<div class="grid"><section class="card"><h2>Model routing</h2><form method="post" action="/route"><label>Describe your task</label><textarea name="task" rows="3" required placeholder="e.g. Explain a simple concept"></textarea><button>Choose a model</button></form>
{% if route %}<div class="result"><b class="route">{{route.model}}</b><br>{{route.reason}}</div>{% endif %}</section>
<section class="card"><h2>Chat completion</h2><form method="post" action="/complete"><label>Your prompt</label><textarea name="prompt" rows="3" required placeholder="Ask the model something..."></textarea><label>Model</label><select name="model"><option value="gpt-4o-mini">gpt-4o-mini (lower cost)</option><option value="gpt-4o">gpt-4o</option></select><button>Run prompt</button></form>
{% if answer %}<div class="result">{{answer}}</div>{% endif %}{% if error %}<div class="result">Error: {{error}}</div>{% endif %}</section></div>
<p class="small">Live model requests require OPENAI_API_KEY to be configured in the Render service environment. Never enter your key in this page.</p>
</main></body></html>
"""

@app.get("/")
def home():
    return render_template_string(PAGE, route=None, answer=None, error=None)

@app.get("/healthz")
def health():
    return {"status": "ok"}

@app.post("/route")
def route():
    try:
        result = choose_model(request.form.get("task", ""))
        return render_template_string(PAGE, route=result, answer=None, error=None)
    except Exception as exc:
        return render_template_string(PAGE, route=None, answer=None, error=str(exc)), 400

@app.post("/complete")
def chat():
    try:
        prompt = request.form.get("prompt", "").strip()
        if not prompt:
            raise ValueError("Please enter a prompt.")
        model = request.form.get("model", "gpt-4o-mini")
        answer, _ = complete([{"role": "user", "content": prompt}], model=model)
        return render_template_string(PAGE, route=None, answer=answer, error=None)
    except Exception as exc:
        return render_template_string(PAGE, route=None, answer=None, error=str(exc)), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
