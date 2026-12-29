"""IntelFlow "editorial intelligence" theme: ivory paper, forest green, antique gold."""
import streamlit as st

PAPER, CARD, LINE = "#F8F5EE", "#FFFFFF", "#E3DDCF"
INK, MUTED = "#1E2521", "#5F675F"
FOREST, FOREST_DARK, GOLD = "#1F4D3A", "#163A2C", "#A8822F"
LEVELS = {"High": "#A63D2F", "Medium": "#9A6B12", "Low": "#2F6B47", "Unrated": "#6B716B"}
SERIF = "'Fraunces', Georgia, 'Times New Roman', serif"
SANS = "'Source Sans 3', 'Source Sans Pro', 'Segoe UI', sans-serif"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Source+Sans+3:wght@400;600;700&display=swap');

header[data-testid="stHeader"], footer, [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"] {{display:none !important;}}
.stApp {{background:{PAPER}; color:{INK};}}
.stApp p, .stApp li, .stApp button, .stApp textarea, .stApp td {{font-family:{SANS};}}
.block-container {{max-width:1200px; padding-top:1.2rem; padding-bottom:4rem;}}

/* top navigation */
.st-key-topnav {{border-bottom:1px solid {INK}; padding-bottom:.35rem; margin-bottom:2rem;}}
.brand {{display:flex; align-items:center; gap:.65rem; font:600 1.45rem {SERIF}; color:{INK}; white-space:nowrap;}}
.brand img {{width:34px; height:34px;}}
.st-key-topnav .stButton>button {{background:transparent; border:0; border-bottom:2px solid transparent; border-radius:0;
  box-shadow:none; color:{MUTED}; min-height:2.6rem; padding:0 .2rem; white-space:nowrap;}}
.st-key-topnav .stButton>button:hover:enabled {{color:{FOREST}; border-bottom-color:{LINE};}}
.st-key-topnav .stButton>button[data-testid="stBaseButton-primary"] {{color:{FOREST}; border-bottom-color:{GOLD};
  background:transparent; font-weight:700;}}

.st-key-topnav .stButton>button[data-testid="stBaseButton-primary"]:hover:enabled,
.st-key-topnav .stButton>button[data-testid="stBaseButton-primary"]:focus:enabled {{background:transparent;
  color:{FOREST}; border-bottom-color:{GOLD};}}

/* buttons and inputs */
.stButton>button, .stDownloadButton>button {{background:{CARD}; color:{INK}; border:1px solid {LINE}; border-radius:4px;
  min-height:2.8rem; transition:border-color .2s, background .2s;}}
.stButton>button:hover:enabled, .stDownloadButton>button:hover {{border-color:{FOREST}; color:{FOREST};}}
.stButton>button[data-testid="stBaseButton-primary"] {{background:{FOREST}; border-color:{FOREST}; color:#fff; font-weight:700;}}
.stButton>button[data-testid="stBaseButton-primary"]:hover:enabled {{background:{FOREST_DARK}; color:#fff;}}
.st-key-panel {{background:{CARD}; border:1px solid {LINE}; border-top:4px solid {FOREST}; border-radius:4px;
  padding:1.6rem 1.7rem; box-shadow:0 14px 34px rgba(50,45,25,.07);}}
.st-key-panel [class*="_ex"] button {{justify-content:flex-start; text-align:left; border:0; border-bottom:1px solid {LINE};
  border-radius:0; min-height:2.6rem; background:transparent;}}
.st-key-panel [class*="_ex"] button>div {{justify-content:flex-start;}}
.stDownloadButton button p {{white-space:normal;}}
.stDownloadButton button div, .stDownloadButton button span {{white-space:normal; overflow:visible;}}
.stTextArea textarea {{background:{PAPER}; font-size:1.05rem;}}

/* typography */
.eyebrow {{color:{GOLD}; font:700 .75rem {SANS}; letter-spacing:.2em; text-transform:uppercase;}}
.hero {{font:500 clamp(2.4rem,4.6vw,4rem)/1.08 {SERIF}; letter-spacing:-.025em; margin:1rem 0 1.3rem;}}
.title {{font:500 clamp(1.8rem,3vw,2.6rem)/1.18 {SERIF}; letter-spacing:-.018em; margin:.45rem 0 .5rem;}}
.lede {{color:{MUTED}; font-size:1.13rem; line-height:1.7; max-width:620px;}}
.muted {{color:{MUTED}; font-size:.95rem; line-height:1.65;}}
.section {{border-top:1px solid {INK}; padding-top:.7rem; margin:2.8rem 0 1.2rem; display:flex; gap:1rem; align-items:baseline;}}
.section span {{font:600 .75rem {SANS}; color:{GOLD}; letter-spacing:.14em;}}
.section b {{font:500 1.55rem {SERIF};}}

/* cards and lists */
.grid {{display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,var(--min,260px)),1fr)); gap:1rem;}}
.card {{background:{CARD}; border:1px solid {LINE}; border-radius:4px; padding:1.25rem 1.35rem;
  box-shadow:0 4px 16px rgba(50,45,25,.045); overflow-wrap:anywhere;}}
.card h4, .row h4 {{font:600 1.08rem/1.35 {SERIF}; margin:0 0 .4rem; padding:0; color:{INK};}}
.card p, .row p {{margin:0; color:{MUTED}; font-size:.95rem; line-height:1.65;}}
.card img {{width:40px; height:40px; margin-bottom:.8rem;}}
.row {{display:grid; grid-template-columns:64px 1fr auto; gap:1rem; padding:1.15rem 0; border-bottom:1px solid {LINE};
  overflow-wrap:anywhere;}}
.num {{font:400 1.8rem/1 {SERIF}; color:{GOLD};}}
.summary {{font:400 1.35rem/1.65 {SERIF}; border-left:3px solid {GOLD}; padding:.2rem 0 .2rem 1.5rem; overflow-wrap:anywhere;}}
.figures {{display:grid; grid-template-columns:1fr 1fr; background:{CARD}; border:1px solid {LINE}; border-radius:4px;}}
.figure {{padding:1rem 1.2rem; border:solid {LINE}; border-width:0 1px 1px 0;}}
.figure strong {{display:block; font:500 2.2rem/1.1 {SERIF}; color:{FOREST};}}
.figure span {{color:{MUTED}; font-size:.85rem;}}
.badge {{display:inline-block; height:max-content; font:700 .68rem {SANS}; padding:.2rem .55rem; border-radius:2px;
  border:1px solid; text-transform:uppercase; letter-spacing:.1em;}}

/* tables */
.scroll {{overflow-x:auto;}}
.table {{width:100%; border-collapse:collapse; background:{CARD}; font-size:.95rem; border:1px solid {LINE};}}
.table th {{text-align:left; padding:.7rem 1rem; color:{FOREST}; font-size:.72rem; letter-spacing:.14em;
  text-transform:uppercase; border-bottom:2px solid {FOREST};}}
.table td {{padding:.95rem 1rem; border:0; border-bottom:1px solid {LINE}; vertical-align:top; line-height:1.6;}}

/* progress and results transition */
.progress {{height:3px; background:{LINE}; overflow:hidden; margin:1.6rem 0;}}
.progress i {{display:block; width:35%; height:100%; background:{FOREST}; animation:slide 1.6s ease-in-out infinite;}}
@keyframes slide {{from {{transform:translateX(-100%);}} to {{transform:translateX(290%);}}}}
.reveal {{animation:rise .6s ease both;}}
@keyframes rise {{from {{opacity:0; transform:translateY(14px);}} to {{opacity:1; transform:none;}}}}
@media (prefers-reduced-motion:reduce) {{.progress i, .reveal {{animation:none;}}}}

/* report reader */
.toc a {{display:block; color:{MUTED} !important; text-decoration:none; padding:.5rem 0; border-bottom:1px solid {LINE};}}
.toc a:hover {{color:{FOREST} !important;}}
[class*="st-key-sec_"] {{background:{CARD}; border:1px solid {LINE}; border-radius:4px; padding:1.8rem 2.4rem;}}
[class*="st-key-sec_"] p, [class*="st-key-sec_"] li {{font-size:1.06rem; line-height:1.8;}}
[class*="st-key-sec_"] h3, [class*="st-key-sec_"] h4 {{font-family:{SERIF}; color:{FOREST};}}
.heading {{font:500 1.6rem/1.3 {SERIF}; border-bottom:2px solid {GOLD}; padding-bottom:.5rem; scroll-margin-top:1rem;}}

@media (max-width:700px) {{
  .st-key-topnav [data-testid="stHorizontalBlock"] {{flex-wrap:wrap;}}
  .st-key-topnav [data-testid="stColumn"] {{min-width:calc(50% - 1rem) !important; flex:1 1 40% !important;}}
  .row {{grid-template-columns:40px 1fr;}}
  [class*="st-key-sec_"] {{padding:1.2rem;}}
}}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)
