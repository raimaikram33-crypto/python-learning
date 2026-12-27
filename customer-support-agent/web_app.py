from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import json
import urllib.error

from app import (
    load_knowledge,
    needs_human,
    needs_product_clarification,
    ask_local_model,
)

HOST = "127.0.0.1"
PORT = 8000
MAX_BODY_BYTES = 16_000

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>NovaStore | Customer Support</title>
<style>
:root{color-scheme:dark;--bg:#0b1020;--panel:#121a2d;--panel2:#18233a;--line:#263550;--text:#edf3ff;--muted:#9aabc5;--accent:#78a9ff;--accent2:#9a8cff;--good:#65d6b0}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50% -20%,#263d68 0%,transparent 55%),var(--bg);color:var(--text);font:15px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,sans-serif;min-height:100vh}
.shell{max-width:1040px;margin:0 auto;padding:28px 18px 22px;min-height:100vh;display:flex;flex-direction:column}
header{display:flex;align-items:center;justify-content:space-between;gap:16px;margin-bottom:24px}
.brand{display:flex;align-items:center;gap:12px}.logo{width:42px;height:42px;border-radius:13px;background:linear-gradient(135deg,var(--accent),var(--accent2));display:grid;place-items:center;color:#10182b;font-weight:900;font-size:20px;box-shadow:0 8px 28px #547ed344}
.brand h1{font-size:18px;letter-spacing:.02em;margin:0}.brand p{font-size:12px;color:var(--muted);margin:2px 0 0}
.status{display:flex;align-items:center;gap:8px;border:1px solid var(--line);border-radius:99px;padding:7px 11px;color:#c6d5eb;font-size:12px;background:#101a2b}.dot{width:7px;height:7px;border-radius:50%;background:var(--good);box-shadow:0 0 10px #65d6b088}
.layout{display:grid;grid-template-columns:260px minmax(0,1fr);gap:18px;flex:1;min-height:620px}
aside,.chat{border:1px solid var(--line);background:#10182acc;border-radius:20px;box-shadow:0 18px 60px #0003}
aside{padding:22px;height:max-content}aside h2{font-size:14px;margin:0 0 12px}aside p{font-size:13px;color:var(--muted);margin:0 0 18px}.item{display:flex;justify-content:space-between;gap:10px;padding:11px 0;border-bottom:1px solid #24314a;font-size:13px}.item:last-child{border:0}.price{color:#c6d7ff;font-weight:700}.tag{display:inline-flex;padding:5px 9px;border:1px solid #2c4263;border-radius:99px;color:#a9c8ff;font-size:11px;margin-top:16px}
.chat{display:flex;flex-direction:column;overflow:hidden;min-height:620px}.chat-head{padding:18px 22px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between}.chat-head strong{font-size:14px}.chat-head span{font-size:12px;color:var(--muted)}
.messages{padding:24px;overflow:auto;flex:1;display:flex;flex-direction:column;gap:17px;max-height:calc(100vh - 260px);min-height:390px}
.welcome{margin:auto;text-align:center;max-width:440px;padding:20px}.welcome-mark{width:54px;height:54px;border-radius:18px;background:#25395d;display:grid;place-items:center;margin:0 auto 14px;color:#b9d0ff;font-size:24px}.welcome h2{font-size:21px;margin:0 0 7px}.welcome p{color:var(--muted);font-size:13px;margin:0 0 20px}
.suggestions{display:flex;flex-wrap:wrap;justify-content:center;gap:8px}.suggestions button{border:1px solid #344766;background:#17243a;color:#cbd9ef;border-radius:99px;padding:8px 11px;font-size:12px;cursor:pointer}.suggestions button:hover{border-color:var(--accent);color:white}
.msg{display:flex;gap:10px;max-width:86%;align-items:flex-start}.msg.user{align-self:flex-end;flex-direction:row-reverse}.avatar{flex:0 0 30px;height:30px;border-radius:10px;display:grid;place-items:center;background:#263a5d;color:#c7d9ff;font-size:11px;font-weight:800}.user .avatar{background:#443d79;color:#e2ddff}.bubble{padding:11px 14px;border-radius:5px 15px 15px 15px;background:#19263d;border:1px solid #293b59;font-size:14px;white-space:pre-wrap;overflow-wrap:anywhere}.user .bubble{background:#2b2a52;border-color:#494578;border-radius:15px 5px 15px 15px}
.composer{padding:16px 18px 18px;border-top:1px solid var(--line);background:#0e1627}.entry{display:flex;gap:10px;align-items:flex-end;border:1px solid #344766;background:#151f33;border-radius:15px;padding:8px}.entry textarea{flex:1;resize:none;border:0;outline:0;background:transparent;color:var(--text);font:inherit;padding:8px;max-height:110px;min-height:42px}.entry textarea::placeholder{color:#8092ad}.send{border:0;border-radius:11px;background:linear-gradient(135deg,#83b5ff,#a69aff);color:#111a2d;font-weight:800;padding:11px 17px;cursor:pointer}.send:disabled{opacity:.45;cursor:wait}.hint{text-align:center;color:#71839e;font-size:11px;margin:9px 0 0}.typing{color:var(--muted);font-size:12px;padding-left:42px}
footer{text-align:center;color:#71839e;font-size:11px;padding:16px 0 0}
@media(max-width:760px){.shell{padding:16px 12px}.layout{grid-template-columns:1fr;min-height:0}aside{order:2}.chat{min-height:590px}.messages{max-height:none}.status{font-size:0}.status .dot{margin:2px}}
</style>
</head>
<body>
<div class="shell">
<header><div class="brand"><div class="logo">N</div><div><h1>NOVASTORE</h1><p>Customer care · Demo experience</p></div></div><div class="status"><i class="dot"></i> Local AI assistant</div></header>
<main class="layout">
<aside><h2>Store information</h2><p>Quick reference for the products available in this demo store.</p>
<div class="item"><span>Wireless Headphones</span><span class="price">$35</span></div>
<div class="item"><span>Smart Watch</span><span class="price">$50</span></div>
<div class="item"><span>Wireless Mouse</span><span class="price">$15</span></div>
<div class="tag">Demo store · Sample catalogue</div>
</aside>
<section class="chat" aria-label="Customer support chat">
<div class="chat-head"><strong>Chat with NovaStore</strong><span>Usually replies in seconds</span></div>
<div class="messages" id="messages" aria-live="polite">
<div class="welcome" id="welcome"><div class="welcome-mark">✦</div><h2>How can we help?</h2><p>Ask about products, prices, delivery or our return policy. This assistant only answers from the demo store guide.</p>
<div class="suggestions"><button data-q="What products do you sell?">View products</button><button data-q="How long does delivery take?">Delivery times</button><button data-q="What is your return policy?">Return policy</button></div></div>
</div>
<div class="composer"><div class="entry"><textarea id="question" rows="1" placeholder="Write your message..." aria-label="Your message"></textarea><button class="send" id="send">Send</button></div><p class="hint">Do not share passwords, OTPs or payment card details.</p></div>
</section>
</main>
<footer>NovaStore is a fictional demonstration business. No real orders or payments are connected.</footer>
</div>
<script>
const messagesEl=document.getElementById('messages'),input=document.getElementById('question'),sendBtn=document.getElementById('send');
let history=[];
function addMessage(role,text){const welcome=document.getElementById('welcome');if(welcome)welcome.remove();const row=document.createElement('div');row.className='msg '+role;const avatar=document.createElement('div');avatar.className='avatar';avatar.textContent=role==='user'?'YOU':'N';const bubble=document.createElement('div');bubble.className='bubble';bubble.textContent=text;row.append(avatar,bubble);messagesEl.append(row);messagesEl.scrollTop=messagesEl.scrollHeight;}
async function sendMessage(text){const question=(text??input.value).trim();if(!question||sendBtn.disabled)return;addMessage('user',question);input.value='';input.style.height='auto';sendBtn.disabled=true;const typing=document.createElement('div');typing.className='typing';typing.textContent='NovaStore is preparing a reply…';messagesEl.append(typing);messagesEl.scrollTop=messagesEl.scrollHeight;
try{const response=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question,history})});const data=await response.json();if(!response.ok)throw new Error(data.error||'The request could not be completed.');typing.remove();addMessage('assistant',data.answer);history.push({role:'user',content:question},{role:'assistant',content:data.answer});history=history.slice(-8);}
catch(error){typing.remove();addMessage('assistant',error.message+' Please check that the local AI service is running.');}
finally{sendBtn.disabled=false;input.focus();}}
sendBtn.addEventListener('click',()=>sendMessage());input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();sendMessage();}});input.addEventListener('input',()=>{input.style.height='auto';input.style.height=Math.min(input.scrollHeight,110)+'px';});document.querySelectorAll('[data-q]').forEach(button=>button.addEventListener('click',()=>sendMessage(button.dataset.q)));
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, payload, content_type="application/json; charset=utf-8"):
        body = payload.encode("utf-8") if isinstance(payload, str) else json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        route = urlsplit(self.path).path
        if route in ("/", "/index.html"):
            self._send(200, PAGE, "text/html; charset=utf-8")
        elif route == "/favicon.ico":
            self.send_response(204)
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
        else:
            self._send(404, {"error": "Not found."})

    def do_POST(self):
        if self.path != "/chat":
            self._send(404, {"error": "Not found."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY_BYTES:
                self._send(413, {"error": "Message is empty or too large."})
                return
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            question = data.get("question", "")
            if not isinstance(question, str) or not question.strip() or len(question) > 2000:
                self._send(400, {"error": "Enter a message under 2,000 characters."})
                return

            raw_history = data.get("history", [])
            history = []
            if isinstance(raw_history, list):
                for item in raw_history[-8:]:
                    if (isinstance(item, dict)
                            and item.get("role") in ("user", "assistant")
                            and isinstance(item.get("content"), str)):
                        history.append({
                            "role": item["role"],
                            "content": item["content"][:2000]
                        })

            if needs_human(question):
                answer = (
                    "This request needs a human support representative. "
                    "I can't access orders, payments, or refunds in this demo. "
                    "Please contact the store's support team for secure assistance."
                )
            elif needs_product_clarification(question):
                answer = (
                    "Which product would you like the price for: Wireless Headphones, "
                    "Smart Watch, or Wireless Mouse?"
                )
            else:
                answer = ask_local_model(question, load_knowledge(), history)

            self._send(200, {"answer": answer})
        except urllib.error.URLError:
            self._send(503, {"error": "I can't reach Ollama. Start Ollama and try again."})
        except TimeoutError:
            self._send(504, {"error": "The AI model took too long to respond. Please try again."})
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send(400, {"error": "The message could not be read. Please try again."})
        except Exception:
            self._send(500, {"error": "Something went wrong. Please try again."})

    def log_message(self, format, *args):
        print("[NovaStore]", format % args)


def main():
    try:
        load_knowledge()
    except Exception as error:
        print(f"Cannot start: {error}")
        return

    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print("=" * 58)
    print("NOVASTORE WEB CHAT")
    print(f"Open http://{HOST}:{PORT} in your browser")
    print("Keep Ollama running with model qwen2.5:7b.")
    print("Press Ctrl+C to stop the web server.")
    print("=" * 58)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down NovaStore web chat...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
