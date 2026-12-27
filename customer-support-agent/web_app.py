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
<meta name="theme-color" content="#080d18">
<title>NovaStore — Support, made simple</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{color-scheme:dark;--bg:#080d18;--surface:#101827;--surface2:#141f31;--line:#253349;--text:#f4f7fc;--muted:#9aa9bd;--blue:#8bb8ff;--mint:#8ce0c5;--lav:#b9a7ff}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--text);font:14px/1.55 'DM Sans',sans-serif;min-height:100vh}button,textarea{font:inherit}
.page-glow{position:fixed;inset:0;pointer-events:none;background:radial-gradient(ellipse 55% 35% at 75% 0%,#233b63aa,transparent 70%),radial-gradient(ellipse 45% 35% at 5% 35%,#26334d55,transparent 70%);z-index:-1}
.wrap{max-width:1220px;margin:auto;padding:0 34px}
.topbar{height:78px;border-bottom:1px solid #ffffff12;display:flex;align-items:center;justify-content:space-between}
.brand{display:flex;align-items:center;gap:12px}.brand-icon{width:38px;height:38px;border:1px solid #a8c9ff66;border-radius:12px;background:linear-gradient(145deg,#a9ccff,#8296ee);color:#0c1830;display:grid;place-items:center;font:800 19px Manrope;box-shadow:0 5px 24px #6f9fff33}.brand-name{font:800 15px Manrope;letter-spacing:.14em}.brand-sub{font-size:10px;letter-spacing:.17em;color:#91a3bc;text-transform:uppercase;margin-top:1px}
.top-right{display:flex;align-items:center;gap:22px}.nav-label{font-size:12px;color:#aebbd0}.demo-pill{display:flex;align-items:center;gap:8px;border:1px solid #30415a;background:#121d2d;padding:8px 12px;border-radius:99px;color:#c6d6e9;font-size:11px}.live-dot{width:7px;height:7px;border-radius:50%;background:var(--mint);box-shadow:0 0 12px #8ce0c5aa}
.hero{padding:54px 0 36px;display:grid;grid-template-columns:1.1fr .9fr;gap:50px;align-items:center}.eyebrow{display:inline-flex;align-items:center;gap:9px;color:#a9c7f2;text-transform:uppercase;letter-spacing:.17em;font-size:10px;font-weight:700}.eyebrow:before{content:'';height:1px;width:23px;background:var(--blue)}h1,h2,h3,p{margin-top:0}.hero h1{font:700 clamp(36px,5vw,58px)/1.08 Manrope;letter-spacing:-.055em;margin:17px 0 17px;max-width:650px}.hero h1 em{font-style:normal;color:#a8c8ff}.hero-copy{color:#a8b5c8;font-size:15px;max-width:530px;line-height:1.8;margin-bottom:25px}.hero-actions{display:flex;align-items:center;gap:18px;flex-wrap:wrap}.primary-link{display:inline-flex;align-items:center;gap:10px;padding:12px 17px;background:#a8c9ff;color:#101a2a;text-decoration:none;border-radius:9px;font-weight:700;font-size:12px;box-shadow:0 8px 30px #719de933}.microcopy{font-size:11px;color:#8293aa}
.hero-art{position:relative;min-height:265px;border:1px solid #354764;border-radius:22px;background:linear-gradient(145deg,#182943,#111a2a 70%);padding:24px;overflow:hidden;box-shadow:0 25px 70px #0005}.art-orb{position:absolute;width:230px;height:230px;border-radius:50%;right:-45px;top:-75px;background:radial-gradient(circle at 35% 35%,#b5d3ff66,#8297d322 48%,transparent 70%);filter:blur(2px)}.art-kicker{position:relative;color:#9fb7d8;text-transform:uppercase;font-size:9px;letter-spacing:.18em}.art-title{position:relative;font:700 24px/1.2 Manrope;margin:9px 0 22px;max-width:230px}.mini-panel{position:relative;display:flex;align-items:center;gap:12px;padding:13px;border:1px solid #ffffff17;background:#0c1524bb;border-radius:13px;margin-top:10px;max-width:310px}.mini-icon{width:35px;height:35px;border-radius:10px;background:#243b5a;display:grid;place-items:center;color:#c4dcff;font-size:16px}.mini-text strong{display:block;font-size:11px}.mini-text span{color:#90a1b9;font-size:10px}.mini-check{margin-left:auto;color:var(--mint);font-size:15px}
.section-head{display:flex;justify-content:space-between;align-items:end;margin:10px 0 15px}.section-head h2{font:700 18px Manrope;margin:0}.section-head p{color:#8798ae;font-size:11px;margin:0}
.catalogue{display:grid;grid-template-columns:repeat(3,1fr);gap:13px;margin-bottom:32px}.product{border:1px solid #293a52;background:linear-gradient(150deg,#142035,#101827);border-radius:15px;padding:17px;min-height:130px;position:relative;overflow:hidden}.product:after{content:'';position:absolute;width:100px;height:100px;right:-40px;bottom:-50px;border-radius:50%;background:#8eb9ff12}.product-top{display:flex;align-items:center;justify-content:space-between;margin-bottom:16px}.product-icon{width:36px;height:36px;border-radius:11px;background:#233651;color:#c5dcff;display:grid;place-items:center;font-size:16px}.product-type{font-size:9px;color:#8498b3;letter-spacing:.13em;text-transform:uppercase}.product h3{font:600 13px Manrope;margin:0 0 4px}.product-bottom{display:flex;justify-content:space-between;align-items:center}.product-desc{font-size:10px;color:#899ab1}.product-price{font:700 15px Manrope;color:#c4d9ff}
.workspace{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:16px;margin-bottom:48px;align-items:stretch}.chat-card,.info-card{border:1px solid #2a3b54;background:#101a2aee;border-radius:18px;overflow:hidden;box-shadow:0 18px 55px #0003}.chat-header{padding:17px 20px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #ffffff12;background:#131f31}.agent-ident{display:flex;align-items:center;gap:11px}.agent-avatar{width:37px;height:37px;border-radius:12px;background:linear-gradient(145deg,#a8c9ff,#9c9ce9);color:#101a2a;display:grid;place-items:center;font:800 16px Manrope}.agent-name strong{display:block;font:700 12px Manrope}.agent-name span{font-size:10px;color:#8fa2bb}.online{font-size:10px;color:var(--mint);display:flex;align-items:center;gap:7px}
.messages{height:390px;overflow:auto;padding:21px;display:flex;flex-direction:column;gap:14px}.welcome{margin:auto;text-align:center;max-width:370px;padding:10px}.welcome-symbol{width:45px;height:45px;margin:0 auto 12px;border:1px solid #3b5575;border-radius:15px;background:#1b2d47;color:#b9d4fa;display:grid;place-items:center;font-size:20px}.welcome h2{font:700 18px Manrope;margin:0 0 7px}.welcome p{color:#92a3ba;font-size:11px;line-height:1.7;margin-bottom:15px}.suggestions{display:flex;flex-wrap:wrap;gap:7px;justify-content:center}.suggestions button{border:1px solid #344967;background:#17253a;color:#c7d6e9;border-radius:99px;padding:7px 10px;font-size:10px;cursor:pointer}.suggestions button:hover{border-color:#91baff;color:#fff}
.msg{display:flex;gap:9px;max-width:88%;align-items:flex-start}.msg.user{align-self:flex-end;flex-direction:row-reverse}.avatar{flex:0 0 27px;height:27px;border-radius:9px;background:#263d5e;color:#c9defd;display:grid;place-items:center;font-size:9px;font-weight:800}.user .avatar{background:#443d70;color:#e4ddff}.bubble{padding:10px 12px;border:1px solid #2b405e;background:#18273c;border-radius:4px 13px 13px 13px;font-size:12px;white-space:pre-wrap;overflow-wrap:anywhere}.user .bubble{background:#29294c;border-color:#484775;border-radius:13px 4px 13px 13px}
.composer{padding:13px 16px 15px;border-top:1px solid #ffffff12;background:#0d1625}.entry{display:flex;align-items:flex-end;gap:9px;border:1px solid #344964;background:#131f31;border-radius:12px;padding:7px}.entry textarea{flex:1;resize:none;min-height:39px;max-height:100px;border:0;outline:0;background:transparent;color:var(--text);font:12px 'DM Sans';padding:10px 8px}.entry textarea::placeholder{color:#7f91aa}.send{width:38px;height:38px;border:0;border-radius:9px;background:#a8c9ff;color:#111b2c;font-weight:900;cursor:pointer}.send:disabled{opacity:.45;cursor:wait}.hint{text-align:center;color:#72849c;font-size:9px;margin:8px 0 0}.typing{color:#95a6bc;font-size:10px;padding-left:36px}
.info-card{padding:20px}.info-card h3{font:700 13px Manrope;margin:0 0 7px}.info-intro{font-size:11px;color:#91a2b9;line-height:1.7;margin-bottom:17px}.info-row{display:flex;gap:10px;padding:12px 0;border-top:1px solid #ffffff12}.info-icon{width:28px;height:28px;border-radius:9px;background:#1e3049;color:#b9d4fa;display:grid;place-items:center;flex:none}.info-row strong{display:block;font-size:10px;margin-bottom:2px}.info-row span{display:block;color:#91a2b9;font-size:10px;line-height:1.5}.privacy-note{border:1px solid #36524e;background:#132522;border-radius:11px;padding:12px;margin-top:16px;color:#a7d9c9;font-size:10px;line-height:1.6}.privacy-note strong{display:block;margin-bottom:3px;color:#c7f1e3}
footer{border-top:1px solid #ffffff12;padding:17px 0 22px;color:#74859c;font-size:10px;display:flex;justify-content:space-between;gap:12px}
@media(max-width:850px){.wrap{padding:0 20px}.hero{grid-template-columns:1fr;gap:25px;padding-top:40px}.hero-art{min-height:220px}.workspace{grid-template-columns:1fr}.info-card{display:grid;grid-template-columns:1fr 1fr;column-gap:20px}.info-card h3,.info-intro,.privacy-note{grid-column:1/-1}.catalogue{gap:9px}.product{padding:13px}}
@media(max-width:560px){.wrap{padding:0 14px}.topbar{height:66px}.nav-label{display:none}.hero{padding:35px 0 28px}.hero h1{font-size:38px}.hero-art{min-height:200px}.catalogue{grid-template-columns:1fr}.product{min-height:0}.product-top{margin-bottom:10px}.workspace{margin-bottom:30px}.messages{height:370px;padding:15px}.chat-header{padding:13px}.info-card{display:block}footer{flex-direction:column}}
</style>
</head>
<body>
<div class="page-glow"></div>
<div class="wrap">
<header class="topbar">
<div class="brand"><div class="brand-icon">N</div><div><div class="brand-name">NOVASTORE</div><div class="brand-sub">Electronics · Everyday, elevated</div></div></div>
<div class="top-right"><span class="nav-label">Product support</span><div class="demo-pill"><i class="live-dot"></i> DEMO EXPERIENCE</div></div>
</header>
<section class="hero">
<div><div class="eyebrow">A better way to get help</div><h1>Good support.<br><em>Without the wait.</em></h1><p class="hero-copy">Explore our everyday tech essentials, get quick answers about your purchase, and find the information you need — all in one place.</p><div class="hero-actions"><a class="primary-link" href="#support">Chat with our assistant <span>↗</span></a><span class="microcopy">Helpful answers, grounded in store information.</span></div></div>
<div class="hero-art"><div class="art-orb"></div><div class="art-kicker">NOVASTORE CUSTOMER CARE</div><div class="art-title">Here when you need a hand.</div><div class="mini-panel"><div class="mini-icon">✦</div><div class="mini-text"><strong>Product questions</strong><span>Clear details, quick answers</span></div><span class="mini-check">✓</span></div><div class="mini-panel"><div class="mini-icon">⌁</div><div class="mini-text"><strong>Delivery & returns</strong><span>Find the policy information</span></div><span class="mini-check">✓</span></div></div>
</section>
<div class="section-head"><h2>Explore the collection</h2><p>Three essentials. Straightforward pricing.</p></div>
<section class="catalogue">
<article class="product"><div class="product-top"><div class="product-icon">♫</div><span class="product-type">Audio</span></div><h3>Wireless Headphones</h3><div class="product-bottom"><span class="product-desc">Bluetooth · Rechargeable</span><span class="product-price">$35</span></div></article>
<article class="product"><div class="product-top"><div class="product-icon">◷</div><span class="product-type">Wearables</span></div><h3>Smart Watch</h3><div class="product-bottom"><span class="product-desc">Fitness · Notifications</span><span class="product-price">$50</span></div></article>
<article class="product"><div class="product-top"><div class="product-icon">⌖</div><span class="product-type">Accessories</span></div><h3>Wireless Mouse</h3><div class="product-bottom"><span class="product-desc">Wireless · Ergonomic</span><span class="product-price">$15</span></div></article>
</section>
<section class="workspace" id="support">
<div class="chat-card">
<div class="chat-header"><div class="agent-ident"><div class="agent-avatar">N</div><div class="agent-name"><strong>NovaStore Assistant</strong><span>Customer support assistant</span></div></div><div class="online"><i class="live-dot"></i> Available now</div></div>
<div class="messages" id="messages" aria-live="polite"><div class="welcome" id="welcome"><div class="welcome-symbol">✦</div><h2>What can we help you with?</h2><p>Ask us about products, pricing, delivery timelines or returns. If a question needs a person, we'll tell you.</p><div class="suggestions"><button data-q="What products do you sell?">Browse products</button><button data-q="How long does delivery take?">Delivery times</button><button data-q="What is your return policy?">Returns policy</button></div></div></div>
<div class="composer"><div class="entry"><textarea id="question" rows="1" placeholder="Type your question here…" aria-label="Your message"></textarea><button class="send" id="send" aria-label="Send message">➤</button></div><p class="hint">For your safety, never share passwords, OTPs or full card details.</p></div>
</div>
<aside class="info-card"><h3>We're here to help</h3><p class="info-intro">Get the basics at a glance. For order-specific matters, this demo assistant will direct you to human support.</p>
<div class="info-row"><div class="info-icon">⌁</div><div><strong>Delivery information</strong><span>Usually 3–5 business days. Charges depend on destination.</span></div></div>
<div class="info-row"><div class="info-icon">↺</div><div><strong>Returns</strong><span>Eligible items can be requested for return within 7 days of receipt.</span></div></div>
<div class="info-row"><div class="info-icon">◎</div><div><strong>Human assistance</strong><span>Order, payment and complaint questions need a support representative.</span></div></div>
<div class="privacy-note"><strong>Your privacy matters</strong>NovaStore will never ask you for your password, OTP or full payment-card number.</div>
</aside>
</section>
<footer><span>© NovaStore · Fictional demonstration storefront</span><span>Local AI support prototype · No real orders or payments</span></footer>
</div>
<script>
const messagesEl=document.getElementById('messages'),input=document.getElementById('question'),sendBtn=document.getElementById('send');
let history=[];
function addMessage(role,text){const welcome=document.getElementById('welcome');if(welcome)welcome.remove();const row=document.createElement('div');row.className='msg '+role;const avatar=document.createElement('div');avatar.className='avatar';avatar.textContent=role==='user'?'YOU':'N';const bubble=document.createElement('div');bubble.className='bubble';bubble.textContent=text;row.append(avatar,bubble);messagesEl.append(row);messagesEl.scrollTop=messagesEl.scrollHeight;}
async function sendMessage(text){const question=(text??input.value).trim();if(!question||sendBtn.disabled)return;addMessage('user',question);input.value='';input.style.height='auto';sendBtn.disabled=true;const typing=document.createElement('div');typing.className='typing';typing.textContent='NovaStore is preparing a reply…';messagesEl.append(typing);messagesEl.scrollTop=messagesEl.scrollHeight;
try{const response=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question,history})});const data=await response.json();if(!response.ok)throw new Error(data.error||'The request could not be completed.');typing.remove();addMessage('assistant',data.answer);history.push({role:'user',content:question},{role:'assistant',content:data.answer});history=history.slice(-8);}
catch(error){typing.remove();addMessage('assistant',error.message+' Please check that the local AI service is running.');}
finally{sendBtn.disabled=false;input.focus();}}
sendBtn.addEventListener('click',()=>sendMessage());input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();sendMessage();}});input.addEventListener('input',()=>{input.style.height='auto';input.style.height=Math.min(input.scrollHeight,100)+'px';});document.querySelectorAll('[data-q]').forEach(button=>button.addEventListener('click',()=>sendMessage(button.dataset.q)));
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
