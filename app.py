import streamlit as st
import json
import hashlib
from pathlib import Path
from rag_pipeline import InfoFlowRAG

# ── User DB ───────────────────────────────────────────────────────────────────
USERS_FILE = "users.json"

def load_users():
    if not Path(USERS_FILE).exists():
        save_users({"admin": hash_pw("infoflow123")})
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(u):
    with open(USERS_FILE, "w") as f:
        json.dump(u, f, indent=2)

def hash_pw(p): return hashlib.sha256(p.encode()).hexdigest()

def try_login(u, p):
    users = load_users()
    return u in users and users[u] == hash_pw(p)

def try_register(u, p, c):
    if not u or not p or not c: return False, "⚠ FILL ALL FIELDS"
    if len(u) < 3: return False, "⚠ USERNAME MIN 3 CHARS"
    if len(p) < 6: return False, "⚠ PASSWORD MIN 6 CHARS"
    if p != c: return False, "⚠ PASSWORDS DON'T MATCH"
    users = load_users()
    if u in users: return False, "⚠ USERNAME TAKEN"
    users[u] = hash_pw(p)
    save_users(users)
    return True, "✓ ACCOUNT CREATED — LOGIN NOW"

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="INFOFLOW AI", page_icon="♦", layout="wide", initial_sidebar_state="collapsed")

# ── MEGA CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@400;500;600;700&family=Share+Tech+Mono&display=swap');

:root {
    --c:   #a78bfa;
    --m:   #f472b6;
    --g:   #34d399;
    --v:   #818cf8;
    --y:   #fbbf24;
    --bg:  #0f0a1e;
    --txt: #f0e8ff;
    --dim: #6d5a9c;
    --card:rgba(255,255,255,.07);
}

*,*::before,*::after{box-sizing:border-box;margin:0;padding:0;}

html,body,[data-testid="stAppViewContainer"],[data-testid="stAppViewContainer"]>.main{
    background:#0f0a1e!important;
    font-family:'Rajdhani',sans-serif!important;
    color:#f0e8ff!important;
    min-height:100vh;
    overflow-x:hidden;
}

/* ── DARK HOLOGRAPHIC BACKGROUND ── */
[data-testid="stAppViewContainer"]::before{
    content:'';position:fixed;inset:0;z-index:0;pointer-events:none;
    background:
        radial-gradient(ellipse 80% 60% at 10% 20%, rgba(139,92,246,.35), transparent),
        radial-gradient(ellipse 60% 50% at 90% 80%, rgba(244,114,182,.28), transparent),
        radial-gradient(ellipse 50% 40% at 50% 50%, rgba(129,140,248,.15), transparent),
        radial-gradient(ellipse 40% 35% at 80% 10%, rgba(52,211,153,.18), transparent),
        radial-gradient(ellipse 30% 25% at 20% 80%, rgba(251,191,36,.12), transparent);
    animation:holo-shift 10s ease-in-out infinite alternate;
}
@keyframes holo-shift{
    0%  {opacity:.8; transform:scale(1);}
    50% {opacity:1;  transform:scale(1.05);}
    100%{opacity:.85;transform:scale(1);}
}

/* Holographic iridescent grid lines */
[data-testid="stAppViewContainer"]::after{
    content:'';position:fixed;inset:0;z-index:0;pointer-events:none;
    background-image:
        linear-gradient(rgba(167,139,250,.06) 1px, transparent 1px),
        linear-gradient(90deg, rgba(167,139,250,.06) 1px, transparent 1px),
        linear-gradient(rgba(244,114,182,.04) 1px, transparent 1px),
        linear-gradient(90deg, rgba(52,211,153,.04) 1px, transparent 1px);
    background-size:50px 50px, 50px 50px, 16px 16px, 16px 16px;
    animation:grid-drift 25s linear infinite;
}
@keyframes grid-drift{from{background-position:0 0,0 0,0 0,0 0;}to{background-position:50px 50px,50px 50px,16px 16px,16px 16px;}}

/* Floating particles — lighter colors */
.particles{position:fixed;inset:0;z-index:1;pointer-events:none;overflow:hidden;}
.p{position:absolute;border-radius:50%;animation:float-p linear infinite;}
@keyframes float-p{0%{transform:translateY(100vh) scale(0);opacity:0;}10%{opacity:.6;}90%{opacity:.2;}100%{transform:translateY(-10vh) scale(1.5);opacity:0;}}

.block-container{padding:0!important;position:relative;z-index:2;max-width:100%!important;}
#MainMenu,footer,header{visibility:hidden!important;}
[data-testid="stSidebar"]{display:none!important;}

/* ══════════════════════════
   GLITCH TITLE (dark on light)
══════════════════════════ */
.glitch-title{
    font-family:'Orbitron',monospace;
    font-size:clamp(1.4rem,3vw,2.2rem);
    font-weight:900;letter-spacing:4px;
    color:var(--txt);
    position:relative;
    background:linear-gradient(135deg,var(--c),var(--m),var(--v));
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
    filter:drop-shadow(0 2px 8px rgba(124,58,237,.3));
    animation:glitch-anim 5s infinite;
}
.glitch-title::before{
    content:attr(data-text);position:absolute;inset:0;
    background:linear-gradient(135deg,var(--m),var(--c));
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
    clip-path:polygon(0 0,100% 0,100% 35%,0 35%);
    animation:glitch-top 5s infinite;
}
.glitch-title::after{
    content:attr(data-text);position:absolute;inset:0;
    background:linear-gradient(135deg,var(--v),var(--m));
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
    clip-path:polygon(0 65%,100% 65%,100% 100%,0 100%);
    animation:glitch-bot 5s infinite;
}
@keyframes glitch-anim{0%,88%,100%{filter:drop-shadow(0 2px 8px rgba(124,58,237,.3));}89%{filter:drop-shadow(3px 0 0 rgba(219,39,119,.5)) drop-shadow(-3px 0 0 rgba(124,58,237,.5));}91%{filter:drop-shadow(0 2px 8px rgba(124,58,237,.3));}}
@keyframes glitch-top{0%,88%,91%,100%{transform:none;}89%{transform:translate(-2px,-1px);}}
@keyframes glitch-bot{0%,88%,92%,100%{transform:none;}89%{transform:translate(2px,1px);}}

/* ══════════════════════════
   GLASSMORPHIC PANELS (light)
══════════════════════════ */
.glass{
    background:rgba(15,10,30,.75);
    backdrop-filter:blur(20px) saturate(150%);
    -webkit-backdrop-filter:blur(20px) saturate(150%);
    border:1px solid rgba(167,139,250,.2);
    box-shadow:
        0 8px 32px rgba(0,0,0,.4),
        0 2px 8px rgba(139,92,246,.15),
        inset 0 1px 0 rgba(167,139,250,.1);
    position:relative;overflow:hidden;
}

.glass::before{
    content:'';position:absolute;top:0;left:0;right:0;height:1px;
    background:linear-gradient(90deg,transparent,rgba(124,58,237,.4),rgba(219,39,119,.4),rgba(79,70,229,.4),transparent);
    animation:top-flow 3s ease-in-out infinite;
}
@keyframes top-flow{0%,100%{opacity:.5;}50%{opacity:1;}}

/* ══════════════════════════
   TOPBAR
══════════════════════════ */
.topbar{
    padding:.9rem 2.5rem;
    display:flex;align-items:center;justify-content:space-between;
    position:relative;overflow:hidden;
    background:rgba(10,6,25,.85);
    backdrop-filter:blur(24px);
    -webkit-backdrop-filter:blur(24px);
    border-bottom:1px solid rgba(167,139,250,.15);
    box-shadow:0 4px 30px rgba(0,0,0,.4);
}
.topbar::after{
    content:'';position:absolute;bottom:0;left:0;right:0;height:2px;
    background:linear-gradient(90deg,var(--v),var(--c),var(--m),var(--g),var(--y),var(--v));
    background-size:400% 100%;
    animation:flow-border 4s linear infinite;
}
@keyframes flow-border{0%{background-position:0%;}100%{background-position:400%;}}

.logo-sub{font-family:'Share Tech Mono',monospace;font-size:.52rem;letter-spacing:3px;color:var(--dim);margin-top:4px;}

.nav-r{display:flex;align-items:center;gap:10px;position:relative;z-index:1;}

.nbadge{
    font-family:'Share Tech Mono',monospace;font-size:.54rem;letter-spacing:2px;
    padding:4px 12px;display:flex;align-items:center;gap:6px;
    border:1px solid;border-radius:2px;
}
.nbadge-c{color:var(--v);border-color:rgba(124,58,237,.3);background:rgba(124,58,237,.08);}
.nbadge-m{color:var(--m);border-color:rgba(219,39,119,.3);background:rgba(219,39,119,.08);}
.nbadge-g{color:var(--g);border-color:rgba(5,150,105,.3);background:rgba(5,150,105,.08);}
.nbadge-off{color:#ef4444;border-color:rgba(239,68,68,.3);background:rgba(239,68,68,.06);}

.ndot{width:7px;height:7px;border-radius:50%;}
.ndot-g{background:var(--g);box-shadow:0 0 6px var(--g);animation:dot-p 1.5s ease-in-out infinite;}
.ndot-r{background:#ef4444;}
@keyframes dot-p{0%,100%{transform:scale(1);opacity:1;}50%{transform:scale(.4);opacity:.3;}}

/* ══════════════════════════
   BUTTONS
══════════════════════════ */
.stButton>button{
    background:linear-gradient(135deg,rgba(124,58,237,.1),rgba(79,70,229,.08))!important;
    border:1px solid rgba(124,58,237,.35)!important;
    color:var(--c)!important;
    font-family:'Orbitron',monospace!important;
    font-size:.58rem!important;letter-spacing:2px!important;
    padding:.7rem 1rem!important;width:100%!important;
    text-transform:uppercase!important;border-radius:4px!important;
    transition:all .25s ease!important;
    box-shadow:0 2px 8px rgba(124,58,237,.1)!important;
    color:var(--c)!important;
}
.stButton>button:hover{
    background:linear-gradient(135deg,var(--c),var(--v))!important;
    border-color:var(--c)!important;color:#fff!important;
    box-shadow:0 4px 20px rgba(124,58,237,.35),0 2px 8px rgba(124,58,237,.2)!important;
    letter-spacing:3px!important;
}

/* ══════════════════════════
   INPUTS
══════════════════════════ */
div[data-testid="stTextInput"] input{
    background:rgba(255,255,255,.08)!important;
    border:1.5px solid rgba(167,139,250,.3)!important;
    border-radius:4px!important;color:#f0e8ff!important;
    font-family:'Rajdhani',sans-serif!important;
    font-size:1rem!important;font-weight:500!important;
    padding:.7rem 1.2rem!important;
    caret-color:var(--c)!important;
    transition:all .3s!important;
    box-shadow:0 1px 4px rgba(124,58,237,.06)!important;
}
div[data-testid="stTextInput"] input:focus{
    border-color:var(--c)!important;
    box-shadow:0 0 0 3px rgba(124,58,237,.12),0 2px 8px rgba(124,58,237,.1)!important;
}
div[data-testid="stTextInput"] input::placeholder{color:var(--dim)!important;}
div[data-testid="stTextInput"] label{display:none!important;}

/* file uploader */
div[data-testid="stFileUploader"],
div[data-testid="stFileUploader"] > div,
section[data-testid="stFileUploaderDropzone"]{
    background:rgba(167,139,250,.1)!important;
    border:2px dashed rgba(167,139,250,.5)!important;
    border-radius:8px!important;
    transition:all .3s!important;
}
div[data-testid="stFileUploader"] *,
div[data-testid="stFileUploader"] p,
div[data-testid="stFileUploader"] span,
div[data-testid="stFileUploader"] small,
div[data-testid="stFileUploader"] label,
section[data-testid="stFileUploaderDropzone"] *{
    color:#f0e8ff!important;
    opacity:1!important;
}
div[data-testid="stFileUploader"] svg,
section[data-testid="stFileUploaderDropzone"] svg{
    fill:#a78bfa!important;
    stroke:#a78bfa!important;
    color:#a78bfa!important;
}
div[data-testid="stFileUploader"]:hover,
section[data-testid="stFileUploaderDropzone"]:hover{
    border-color:#f472b6!important;
    background:rgba(244,114,182,.12)!important;
    box-shadow:0 4px 20px rgba(167,139,250,.2)!important;
}
/* Browse files button inside uploader */
div[data-testid="stFileUploader"] button,
section[data-testid="stFileUploaderDropzone"] button{
    background:linear-gradient(135deg,#7c3aed,#db2777)!important;
    color:#fff!important;
    border:none!important;
    border-radius:4px!important;
    font-family:'Orbitron',monospace!important;
    font-size:.6rem!important;
    letter-spacing:1px!important;
    padding:.5rem 1rem!important;
    box-shadow:0 2px 12px rgba(167,139,250,.4)!important;
}

/* ══════════════════════════
   METRIC CARDS
══════════════════════════ */
.mc-wrap{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;}

.mc{
    padding:14px 6px;text-align:center;position:relative;overflow:hidden;
    background:rgba(15,10,30,.7);
    backdrop-filter:blur(10px);
    border-radius:8px;
}

.mc-c{border:1px solid rgba(124,58,237,.2);box-shadow:0 2px 12px rgba(124,58,237,.1);}
.mc-m{border:1px solid rgba(219,39,119,.2);box-shadow:0 2px 12px rgba(219,39,119,.1);}
.mc-g{border:1px solid rgba(5,150,105,.2);box-shadow:0 2px 12px rgba(5,150,105,.1);}

.mc::before{content:'';position:absolute;top:0;left:0;right:0;height:3px;border-radius:6px 6px 0 0;}
.mc-c::before{background:linear-gradient(90deg,var(--c),var(--v));}
.mc-m::before{background:linear-gradient(90deg,var(--m),var(--v));}
.mc-g::before{background:linear-gradient(90deg,var(--g),var(--c));}

.mc-val{font-family:'Orbitron',monospace;font-size:1.8rem;font-weight:900;line-height:1;}
.mc-c .mc-val{color:#a78bfa;text-shadow:0 0 15px rgba(167,139,250,.6);}
.mc-m .mc-val{color:#f472b6;text-shadow:0 0 15px rgba(244,114,182,.6);}
.mc-g .mc-val{color:#34d399;text-shadow:0 0 15px rgba(52,211,153,.6);}
.mc-lbl{font-family:'Share Tech Mono',monospace;font-size:.5rem;letter-spacing:2px;margin-top:4px;color:#6d5a9c;}

/* ══════════════════════════
   SECTION HEADERS
══════════════════════════ */
.s-hdr{
    font-family:'Share Tech Mono',monospace;font-size:.58rem;letter-spacing:3px;
    margin-bottom:10px;padding-bottom:8px;
    display:flex;align-items:center;gap:8px;
}
.s-hdr::before{content:'//';color:var(--m);}
.s-hdr-c{color:var(--c);border-bottom:1px solid rgba(124,58,237,.15);}
.s-hdr-m{color:var(--m);border-bottom:1px solid rgba(219,39,119,.15);}
.s-hdr-v{color:var(--v);border-bottom:1px solid rgba(79,70,229,.15);}
.s-hdr-g{color:var(--g);border-bottom:1px solid rgba(5,150,105,.15);}

/* ══════════════════════════
   SAMPLE QUERY CHIPS
══════════════════════════ */
.sq-wrap .stButton>button{
    background:rgba(255,255,255,.88)!important;
    border:1px solid rgba(255,255,255,.5)!important;
    color:var(--dim)!important;
    font-family:'Rajdhani',sans-serif!important;
    font-size:.78rem!important;letter-spacing:.5px!important;
    text-transform:none!important;
    text-align:left!important;padding:.4rem .8rem!important;
    box-shadow:0 1px 3px rgba(124,58,237,.06)!important;
    transition:all .2s!important;
}
.sq-wrap .stButton>button:hover{
    border-color:var(--c)!important;color:var(--c)!important;
    background:rgba(124,58,237,.04)!important;
    box-shadow:0 2px 10px rgba(124,58,237,.15)!important;
    letter-spacing:.5px!important;
}

/* ══════════════════════════
   CHAT MESSAGES
══════════════════════════ */
.mu{
    background:rgba(79,70,229,.15);
    backdrop-filter:blur(12px);
    border:1px solid rgba(129,140,248,.25);border-right:3px solid var(--v);
    border-radius:12px 2px 12px 12px;
    padding:1rem 1.4rem;margin:.8rem 0;margin-left:18%;
    font-size:.93rem;line-height:1.6;position:relative;color:#f0e8ff;
    animation:slide-r .4s cubic-bezier(.34,1.56,.64,1);
    box-shadow:0 4px 20px rgba(79,70,229,.12);
}
.mu::before{
    content:'YOU';position:absolute;top:-9px;right:10px;
    font-family:'Share Tech Mono',monospace;font-size:.46rem;letter-spacing:2px;
    color:#818cf8;background:#0f0a1e;padding:0 8px;
}

.mb{
    background:rgba(15,10,30,.75);
    backdrop-filter:blur(12px);
    border:1px solid rgba(167,139,250,.2);border-left:3px solid var(--c);
    border-radius:2px 12px 12px 12px;
    padding:1.2rem 1.5rem;margin:.8rem 0;margin-right:18%;
    font-size:.93rem;line-height:1.8;position:relative;color:#f0e8ff;
    animation:slide-l .4s cubic-bezier(.34,1.56,.64,1);
    box-shadow:0 4px 24px rgba(124,58,237,.1);
}
.mb::before{
    content:'INFOFLOW AI ♦';position:absolute;top:-9px;left:10px;
    font-family:'Share Tech Mono',monospace;font-size:.46rem;letter-spacing:2px;
    background:linear-gradient(90deg,var(--c),var(--m));
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
    background-color:#f8f7ff;padding:0 8px;
}
.mb::after{
    content:'♦';position:absolute;bottom:8px;right:12px;
    color:rgba(124,58,237,.12);font-size:1.2rem;
    animation:spin-slow 10s linear infinite;
}
@keyframes spin-slow{from{transform:rotate(0)}to{transform:rotate(360deg)}}

@keyframes slide-r{from{opacity:0;transform:translateX(30px) scale(.95)}to{opacity:1;transform:translateX(0) scale(1)}}
@keyframes slide-l{from{opacity:0;transform:translateX(-30px) scale(.95)}to{opacity:1;transform:translateX(0) scale(1)}}

.srcs{margin-top:10px;padding-top:8px;border-top:1px solid rgba(124,58,237,.1);display:flex;align-items:center;flex-wrap:wrap;gap:5px;}
.srcs-l{font-family:'Share Tech Mono',monospace;font-size:.46rem;letter-spacing:2px;color:var(--dim);}
.s-chip{
    font-family:'Share Tech Mono',monospace;font-size:.56rem;
    color:var(--c);border:1px solid rgba(124,58,237,.25);
    background:rgba(124,58,237,.06);padding:2px 12px;border-radius:2px;
}

/* ══════════════════════════
   WELCOME CARD
══════════════════════════ */
.wc{
    padding:2rem 2.5rem;margin-bottom:1rem;position:relative;overflow:hidden;
    background:rgba(15,10,30,.78);
    backdrop-filter:blur(20px);
    -webkit-backdrop-filter:blur(20px);
    border:1px solid rgba(167,139,250,.18);
    border-radius:12px;
    box-shadow:0 8px 40px rgba(0,0,0,.4),0 2px 8px rgba(139,92,246,.15);
}
.wc::before{content:'';position:absolute;inset:0;background:radial-gradient(ellipse 60% 60% at 80% 20%,rgba(124,58,237,.04),transparent);}
.wc-c{position:absolute;width:16px;height:16px;border-style:solid;}
.wc-tl{top:10px;left:10px;border-color:var(--c);border-width:2px 0 0 2px;}
.wc-tr{top:10px;right:10px;border-color:var(--m);border-width:2px 2px 0 0;}
.wc-bl{bottom:10px;left:10px;border-color:var(--v);border-width:0 0 2px 2px;}
.wc-br{bottom:10px;right:10px;border-color:var(--g);border-width:0 2px 2px 0;}

.wc-title{
    font-family:'Orbitron',monospace;font-size:.78rem;letter-spacing:3px;
    background:linear-gradient(90deg,var(--c),var(--m),var(--v));
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
    margin-bottom:10px;position:relative;z-index:1;
}
.wc-body{font-size:.9rem;line-height:1.75;color:#c4b5fd;position:relative;z-index:1;}

.cg{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-top:14px;position:relative;z-index:1;}
.ci{
    padding:8px 10px;font-family:'Share Tech Mono',monospace;
    font-size:.62rem;letter-spacing:1px;text-align:center;
    background:rgba(15,10,30,.6);backdrop-filter:blur(8px);border-radius:4px;transition:all .3s;
}
.ci:nth-child(1){border:1px solid rgba(124,58,237,.2);color:var(--c);}
.ci:nth-child(2){border:1px solid rgba(219,39,119,.2);color:var(--m);}
.ci:nth-child(3){border:1px solid rgba(79,70,229,.2);color:var(--v);}
.ci:nth-child(4){border:1px solid rgba(5,150,105,.2);color:var(--g);}
.ci:nth-child(5){border:1px solid rgba(217,119,6,.2);color:var(--y);}
.ci:nth-child(6){border:1px solid rgba(124,58,237,.2);color:var(--c);}
.ci:hover{box-shadow:0 2px 12px rgba(124,58,237,.15);transform:translateY(-1px);}

/* ══════════════════════════
   CHAT INPUT
══════════════════════════ */
[data-testid="stChatInput"] textarea{
    background:rgba(15,10,30,.8)!important;
    border:1.5px solid rgba(167,139,250,.3)!important;
    color:#f0e8ff!important;
    font-family:'Rajdhani',sans-serif!important;
    font-size:1rem!important;font-weight:500!important;
    border-radius:6px!important;
    caret-color:var(--c)!important;
    box-shadow:0 2px 8px rgba(124,58,237,.06)!important;
}
[data-testid="stChatInput"] textarea:focus{
    border-color:var(--c)!important;
    box-shadow:0 0 0 3px rgba(124,58,237,.1),0 2px 12px rgba(124,58,237,.12)!important;
}
[data-testid="stChatInput"] textarea::placeholder{color:var(--dim)!important;}

/* ══════════════════════════
   LOGIN PAGE
══════════════════════════ */
.login-logo{text-align:center;padding:2.5rem 0 2rem;animation:fade-dn .8s ease;}
@keyframes fade-dn{from{opacity:0;transform:translateY(-20px)}to{opacity:1;transform:translateY(0)}}
@keyframes fade-up{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}

.auth-card{
    background:rgba(15,10,30,.82);
    backdrop-filter:blur(24px);
    -webkit-backdrop-filter:blur(24px);
    border:1px solid rgba(167,139,250,.2);
    border-radius:12px;
    padding:2rem 2.2rem 1.8rem;position:relative;overflow:hidden;
    box-shadow:0 16px 60px rgba(0,0,0,.5),0 4px 16px rgba(139,92,246,.2);
    animation:fade-up .8s ease .2s both;
}
.auth-card::before{
    content:'';position:absolute;top:0;left:0;right:0;height:3px;
    background:linear-gradient(90deg,var(--c),var(--m),var(--v),var(--g),var(--c));
    background-size:400% 100%;animation:flow-border 3s linear infinite;
}
.c-tl{position:absolute;top:10px;left:10px;width:14px;height:14px;border-top:2px solid var(--c);border-left:2px solid var(--c);}
.c-tr{position:absolute;top:10px;right:10px;width:14px;height:14px;border-top:2px solid var(--m);border-right:2px solid var(--m);}
.c-bl{position:absolute;bottom:10px;left:10px;width:14px;height:14px;border-bottom:2px solid var(--v);border-left:2px solid var(--v);}
.c-br{position:absolute;bottom:10px;right:10px;width:14px;height:14px;border-bottom:2px solid var(--g);border-right:2px solid var(--g);}

.flabel{font-family:'Share Tech Mono',monospace;font-size:.56rem;letter-spacing:3px;color:var(--c);margin-bottom:4px;margin-top:1rem;}
.flabel::before{content:'▸ ';color:var(--m);}

.msg-err{background:rgba(239,68,68,.05);border:1px solid rgba(239,68,68,.3);border-left:3px solid #ef4444;padding:.65rem 1rem;margin-top:.8rem;font-family:'Share Tech Mono',monospace;font-size:.62rem;letter-spacing:1px;color:#dc2626;border-radius:2px;animation:shake .4s ease;}
.msg-ok{background:rgba(5,150,105,.05);border:1px solid rgba(5,150,105,.3);border-left:3px solid var(--g);padding:.65rem 1rem;margin-top:.8rem;font-family:'Share Tech Mono',monospace;font-size:.62rem;letter-spacing:1px;color:var(--g);border-radius:2px;}
@keyframes shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}

.ndiv{height:1px;margin:1.2rem 0;background:linear-gradient(90deg,transparent,rgba(124,58,237,.25),rgba(219,39,119,.25),transparent);}

.tag-row{display:flex;gap:8px;justify-content:center;margin:1.5rem 0 0;animation:fade-up .8s ease .5s both;}
.tag{font-family:'Share Tech Mono',monospace;font-size:.5rem;letter-spacing:2px;padding:4px 12px;border:1px solid;border-radius:20px;}
.tag-c{color:var(--c);border-color:rgba(124,58,237,.3);background:rgba(124,58,237,.06);}
.tag-m{color:var(--m);border-color:rgba(219,39,119,.3);background:rgba(219,39,119,.06);}
.tag-g{color:var(--g);border-color:rgba(5,150,105,.3);background:rgba(5,150,105,.06);}

::-webkit-scrollbar{width:4px;}
::-webkit-scrollbar-track{background:rgba(15,10,30,.5);}
::-webkit-scrollbar-thumb{background:linear-gradient(var(--c),var(--m));border-radius:4px;}
.stSpinner>div{color:var(--c)!important;}
.stAlert{border-radius:4px!important;}
</style>

<!-- Floating particles (light pastel colors) -->
<div class="particles" id="particles"></div>
<script>
const P = document.getElementById('particles');
const colors = ['rgba(124,58,237,.3)','rgba(219,39,119,.3)','rgba(79,70,229,.25)','rgba(5,150,105,.25)','rgba(217,119,6,.2)'];
for(let i=0;i<18;i++){
    const d = document.createElement('div');
    d.className='p';
    const size = Math.random()*3+1;
    d.style.cssText = `
        width:${size}px;height:${size}px;
        left:${Math.random()*100}%;
        background:${colors[Math.floor(Math.random()*colors.length)]};
        animation-duration:${Math.random()*18+10}s;
        animation-delay:-${Math.random()*18}s;
    `;
    P.appendChild(d);
}
</script>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "logged_in"    not in st.session_state: st.session_state.logged_in    = False
if "current_user" not in st.session_state: st.session_state.current_user = ""
if "auth_tab"     not in st.session_state: st.session_state.auth_tab     = "login"
if "auth_msg"     not in st.session_state: st.session_state.auth_msg     = {"type":"","text":""}
if "rag"          not in st.session_state: st.session_state.rag          = InfoFlowRAG()
if "messages"     not in st.session_state: st.session_state.messages     = []
if "doc_count"    not in st.session_state: st.session_state.doc_count    = 0
if "chunk_count"  not in st.session_state: st.session_state.chunk_count  = 0

# ══════════════════════════════════════════════════════════════════
# LOGIN PAGE
# ══════════════════════════════════════════════════════════════════
if not st.session_state.logged_in:
    _, center, _ = st.columns([1,2,1])
    with center:
        st.markdown("""
        <div class="login-logo">
            <div class="glitch-title" data-text="♦ INFOFLOW AI ♦">♦ INFOFLOW AI ♦</div>
            <div style="font-family:'Share Tech Mono',monospace;font-size:.55rem;letter-spacing:5px;color:var(--dim);margin-top:8px;">
                SECURE KNOWLEDGE ACCESS PORTAL
            </div>
        </div>
        """, unsafe_allow_html=True)

        col1,col2 = st.columns(2)
        with col1:
            if st.button("⬡  LOGIN",key="tl"):
                st.session_state.auth_tab="login"; st.session_state.auth_msg={"type":"","text":""}; st.rerun()
        with col2:
            if st.button("◈  REGISTER",key="tr"):
                st.session_state.auth_tab="register"; st.session_state.auth_msg={"type":"","text":""}; st.rerun()

        st.markdown('<div class="auth-card"><div class="c-tl"></div><div class="c-tr"></div><div class="c-bl"></div><div class="c-br"></div></div>', unsafe_allow_html=True)

        if st.session_state.auth_tab == "login":
            st.markdown('<div class="flabel">USER ID</div>', unsafe_allow_html=True)
            username = st.text_input("u","",placeholder="enter username...",label_visibility="collapsed",key="lu")
            st.markdown('<div class="flabel">ACCESS KEY</div>', unsafe_allow_html=True)
            password = st.text_input("p","",placeholder="enter password...",type="password",label_visibility="collapsed",key="lp")
            if st.button("⚡  INITIALIZE SESSION"):
                if not username or not password:
                    st.session_state.auth_msg={"type":"err","text":"⚠ ENTER USERNAME AND PASSWORD"}
                elif try_login(username,password):
                    st.session_state.logged_in=True; st.session_state.current_user=username
                    st.session_state.auth_msg={"type":"","text":""}; st.rerun()
                else:
                    st.session_state.auth_msg={"type":"err","text":"⚠ ACCESS DENIED — INVALID CREDENTIALS"}
                st.rerun()
        else:
            st.markdown('<div class="flabel">CHOOSE USERNAME</div>', unsafe_allow_html=True)
            nu = st.text_input("nu","",placeholder="min 3 characters...",label_visibility="collapsed",key="ru")
            st.markdown('<div class="flabel">CREATE PASSWORD</div>', unsafe_allow_html=True)
            np_ = st.text_input("np","",placeholder="min 6 characters...",type="password",label_visibility="collapsed",key="rp")
            st.markdown('<div class="flabel">CONFIRM PASSWORD</div>', unsafe_allow_html=True)
            cp_ = st.text_input("cp","",placeholder="repeat password...",type="password",label_visibility="collapsed",key="rc")
            if st.button("◈  CREATE ACCOUNT"):
                ok,msg = try_register(nu,np_,cp_)
                st.session_state.auth_msg={"type":"ok" if ok else "err","text":msg}
                if ok: st.session_state.auth_tab="login"
                st.rerun()

        if st.session_state.auth_msg["text"]:
            cls = "msg-err" if st.session_state.auth_msg["type"]=="err" else "msg-ok"
            st.markdown(f'<div class="{cls}">{st.session_state.auth_msg["text"]}</div>', unsafe_allow_html=True)

        st.markdown("""
        <div class="ndiv"></div>
        <div class="tag-row">
            <span class="tag tag-c">RAG POWERED</span>
            <span class="tag tag-m">LOCAL LLM</span>
            <span class="tag tag-g">ZERO CLOUD</span>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════
# MAIN APP
# ══════════════════════════════════════════════════════════════════
else:
    ollama_ok = st.session_state.rag.check_ollama()
    badge = '<span class="nbadge nbadge-g"><span class="ndot ndot-g"></span> NEURAL CORE ONLINE</span>' if ollama_ok else '<span class="nbadge nbadge-off"><span class="ndot ndot-r"></span> OLLAMA OFFLINE</span>'

    st.markdown(f"""
    <div class="topbar">
        <div style="position:relative;z-index:1;">
            <div class="glitch-title" data-text="♦ INFOFLOW AI ♦" style="font-size:1.4rem;">♦ INFOFLOW AI ♦</div>
            <div class="logo-sub">RETRIEVAL AUGMENTED GENERATION · LOCAL LLM · ZERO CLOUD</div>
        </div>
        <div class="nav-r">
            <span style="font-family:'Share Tech Mono',monospace;font-size:.55rem;letter-spacing:2px;color:var(--dim);">
                USER: <span style="color:var(--c);text-shadow:0 0 8px var(--c);">{st.session_state.current_user.upper()}</span>
            </span>
            <span class="nbadge nbadge-c">RAG v2</span>
            <span class="nbadge nbadge-m">TINYLLAMA</span>
            {badge}
        </div>
    </div>
    """, unsafe_allow_html=True)

    left,right = st.columns([1,2.4],gap="small")

    with left:
        # Metrics
        st.markdown(f"""
        <div class="glass" style="padding:1.2rem;margin-bottom:1rem;">
            <div class="s-hdr s-hdr-c">SYS METRICS</div>
            <div class="mc-wrap">
                <div class="mc mc-c"><div class="mc-val">{st.session_state.doc_count}</div><div class="mc-lbl">DOCS</div></div>
                <div class="mc mc-m"><div class="mc-val">{st.session_state.chunk_count}</div><div class="mc-lbl">VECS</div></div>
                <div class="mc mc-g"><div class="mc-val">{len(st.session_state.messages)}</div><div class="mc-lbl">QRYS</div></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="glass" style="padding:1.2rem;margin-bottom:1rem;"><div class="s-hdr s-hdr-m">DATA INGESTION</div>', unsafe_allow_html=True)
        uploaded_files = st.file_uploader("f",type=["pdf","docx"],accept_multiple_files=True,label_visibility="collapsed")
        if st.button("⚡  INGEST DOCUMENTS"):
            if uploaded_files:
                upload_dir=Path("uploaded_docs"); upload_dir.mkdir(exist_ok=True)
                saved=[]
                for f in uploaded_files:
                    p=upload_dir/f.name; p.write_bytes(f.read()); saved.append(str(p))
                with st.spinner("Vectorizing..."):
                    r=st.session_state.rag.ingest_documents(saved)
                    st.session_state.doc_count+=r["docs"]; st.session_state.chunk_count+=r["chunks"]
                st.success(f"✅ {r['docs']} docs · {r['chunks']} vectors")
                st.rerun()
            else: st.warning("Upload files first")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="glass" style="padding:1.2rem;margin-bottom:1rem;"><div class="s-hdr s-hdr-v">SAMPLE QUERIES</div>', unsafe_allow_html=True)
        for q in ["What are the leave policies?","Summarize onboarding process","IT support procedures?","Reimbursement policy?"]:
            st.markdown('<div class="sq-wrap">', unsafe_allow_html=True)
            if st.button(q,key=f"sq_{q}"):
                st.session_state.messages.append({"role":"user","content":q}); st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        if st.button("↺  CLEAR CHAT"): st.session_state.messages=[]; st.rerun()
        if st.button("🔒  LOGOUT"):
            for k in ["logged_in","current_user","messages","doc_count","chunk_count"]:
                st.session_state[k]=False if k=="logged_in" else (""  if k=="current_user" else ([]) if k=="messages" else 0)
            st.rerun()
        if not ollama_ok: st.error("Run `ollama serve` in terminal!")

    with right:
        if not st.session_state.messages:
            st.markdown("""
            <div class="wc">
                <div class="wc-c wc-tl"></div><div class="wc-c wc-tr"></div>
                <div class="wc-c wc-bl"></div><div class="wc-c wc-br"></div>
                <div class="wc-title">♦ SYSTEM READY — AWAITING INPUT</div>
                <div class="wc-body">Upload your organization's documents on the left, click INGEST, then ask anything in natural language. Powered entirely by local AI — zero cloud, zero cost.</div>
                <div class="cg">
                    <div class="ci">POLICY LOOKUPS</div><div class="ci">HR QUESTIONS</div>
                    <div class="ci">IT SUPPORT</div><div class="ci">DOC SUMMARY</div>
                    <div class="ci">SOURCE CITATIONS</div><div class="ci">ONBOARDING</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        for msg in st.session_state.messages:
            if msg["role"]=="user":
                st.markdown(f'<div class="mu">{msg["content"]}</div>', unsafe_allow_html=True)
            else:
                srcs=""
                if msg.get("sources"):
                    scores = msg.get("scores", [])
                    chips  = ""
                    for i, src in enumerate(msg["sources"]):
                        conf = scores[i] if i < len(scores) else 0
                        col  = "var(--c)" if conf>=70 else "var(--y)" if conf>=40 else "var(--m)"
                        chips += f'<span class="s-chip" style="border-color:{col}30;color:{col};box-shadow:0 0 8px {col}30;">{src} <span style="opacity:.6;font-size:.45rem;">{conf}%</span></span>'
                    srcs = f'<div class="srcs"><span class="srcs-l">SRC //</span> {chips}</div>'
                st.markdown(f'<div class="mb">{msg["content"]}{srcs}</div>', unsafe_allow_html=True)

        # ── Query mode selector ───────────────────────────────────────────────
        if "query_mode" not in st.session_state:
            st.session_state.query_mode = "chat"

        st.markdown("""
        <div style="display:flex;gap:8px;margin-bottom:8px;flex-wrap:wrap;">
            <span style="font-family:'Share Tech Mono',monospace;font-size:.55rem;letter-spacing:2px;color:#9d8ec0;align-self:center;">MODE:</span>
        </div>
        """, unsafe_allow_html=True)

        mc1, mc2, mc3 = st.columns(3)
        with mc1:
            if st.button("💬 CHAT", key="mode_chat"):
                st.session_state.query_mode = "chat"; st.rerun()
        with mc2:
            if st.button("📄 SUMMARIZE", key="mode_sum"):
                st.session_state.query_mode = "summarize"; st.rerun()
        with mc3:
            if st.button("⚖️ COMPARE", key="mode_cmp"):
                st.session_state.query_mode = "compare"; st.rerun()

        active_mode = st.session_state.query_mode
        mode_color = {"chat":"#7c3aed","summarize":"#059669","compare":"#db2777"}[active_mode]
        st.markdown(f'<div style="font-family:\'Share Tech Mono\',monospace;font-size:.5rem;letter-spacing:2px;color:{mode_color};margin-bottom:6px;text-align:right;">ACTIVE: {active_mode.upper()} MODE</div>', unsafe_allow_html=True)

        # ── Chat input ────────────────────────────────────────────────────────
        placeholder = {
            "chat":      "♦  query the knowledge base...",
            "summarize": "♦  what to summarize? (or click send for full summary)",
            "compare":   "♦  e.g. compare leave policy 2024 vs 2025...",
        }[active_mode]

        user_input = st.chat_input(placeholder)
        if user_input or (active_mode == "summarize" and st.session_state.get("do_summarize")):
            question = user_input or "Summarize all documents"
            st.session_state.messages.append({"role":"user","content":f"[{active_mode.upper()}] {question}"})
            with st.spinner("scanning..."):
                if st.session_state.doc_count == 0:
                    answer = "⚠ No documents ingested. Upload files on the left first."
                    sources, scores = [], []
                else:
                    history = [m for m in st.session_state.messages[:-1]]
                    result  = st.session_state.rag.query(question, history=history, mode=active_mode)
                    answer  = result["answer"]
                    sources = result["sources"]
                    scores  = result.get("scores", [])

            st.session_state.messages.append({
                "role":    "assistant",
                "content": answer,
                "sources": sources,
                "scores":  scores,
                "mode":    active_mode,
            })
            st.rerun()
