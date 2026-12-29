"""Reusable UI pieces. All model-generated text is HTML-escaped here."""
import base64
import html

import plotly.graph_objects as go
import streamlit as st

from styles import INK, LEVELS, LINE, MUTED

LIST_KEYS = ("key_insights", "market_opportunities", "competitor_insights",
             "customer_insights", "risk_overview", "strategic_recommendations")


def esc(value) -> str:
    text = " ".join(str(value if value is not None else "").split())
    return html.escape(text).replace("$", "&#36;").replace("*", "&#42;").replace("_", "&#95;").replace("`", "&#96;")


def level(value) -> str:
    value = str(value or "").strip().title()
    return value if value in LEVELS else "Unrated"


def normalise(data) -> dict:
    """Return a dictionary with predictable types, whatever the model produced."""
    data = data if isinstance(data, dict) else {}
    clean = {"dashboard_title": str(data.get("dashboard_title") or ""),
             "executive_summary": str(data.get("executive_summary") or "")}
    for key in LIST_KEYS:
        items = data.get(key)
        items = items if isinstance(items, list) else []
        clean[key] = [i if isinstance(i, dict) else {"title": str(i), "name": str(i), "risk": str(i)}
                      for i in items if i]
    return clean


def render(markup: str):
    st.markdown(markup, unsafe_allow_html=True)


def _icon_uri(paths: str, color="#1F4D3A") -> str:
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
           f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


ICONS = {
    "market": '<path d="M3 3v18h18"/><path d="m7 15 4-5 3 3 6-7"/>',
    "competitor": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "customer": '<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-6 7-6s7 2 7 6"/><path d="M16 4a4 4 0 0 1 0 8m2 3c2 1 4 3 4 6"/>',
    "risk": '<path d="M12 3 4 6v6c0 5 4 8 8 9 4-1 8-4 8-9V6z"/><path d="M12 8v5m0 3h.01"/>',
}
LOGO = _icon_uri('<rect x="1" y="1" width="22" height="22" fill="#1F4D3A" stroke="none"/>'
                 '<path d="M6 17l4-5 3 3 5-8" stroke="#D9B65C" stroke-width="2"/>')


def header(eyebrow: str, title: str, subtitle: str = ""):
    render(f'<div class="eyebrow">{esc(eyebrow)}</div><div class="title">{esc(title)}</div>'
           f'<div class="lede">{esc(subtitle)}</div>')


def section(title: str, kicker: str = ""):
    render(f'<div class="section">{f"<span>{esc(kicker)}</span>" if kicker else ""}<b>{esc(title)}</b></div>')


def grid(cards: list, min_width: int = 260):
    render(f'<div class="grid" style="--min:{min_width}px">{"".join(cards)}</div>')


def card(title, body="", icon="") -> str:
    image = f'<img alt="" src="{_icon_uri(ICONS[icon])}">' if icon else ""
    return f'<div class="card">{image}<h4>{esc(title)}</h4><p>{esc(body)}</p></div>'


def badge(value) -> str:
    name = level(value)
    color = LEVELS[name]
    return f'<span class="badge" style="color:{color};border-color:{color}66">{name}</span>'


def figures(items: list):
    cells = "".join(f'<div class="figure"><strong>{int(v)}</strong><span>{esc(k)}</span></div>' for k, v in items)
    render(f'<div class="figures">{cells}</div>')


def numbered(items: list, title_key: str, rating_key: str = ""):
    """Editorial numbered list."""
    render("".join(
        f'<div class="row"><div class="num">{n:02d}</div><div><h4>{esc(i.get(title_key))}</h4>'
        f'<p>{esc(i.get("description"))}</p></div><div>{badge(i.get(rating_key)) if rating_key else ""}</div></div>'
        for n, i in enumerate(items, 1)))


def table(columns: list, rows: list):
    """`rows` hold ready-made HTML cells, so escape before passing them in."""
    head = "".join(f"<th>{c}</th>" for c in columns)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    render(f'<div class="scroll"><table class="table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def competitor_table(items: list):
    table(["Competitor or alternative", "Strength", "Weakness"],
          [[f'<b>{esc(i.get("name") or "Unnamed alternative")}</b>', esc(i.get("strength") or "Not stated"),
            esc(i.get("weakness") or "Not stated")] for i in items])


def risk_table(risks: list):
    order = list(LEVELS)
    table(["Risk", "Severity", "Mitigation"],
          [[f'<b>{esc(r.get("risk"))}</b>', badge(r.get("severity")), esc(r.get("mitigation") or "Not stated")]
           for r in sorted(risks, key=lambda r: order.index(level(r.get("severity"))))])


def level_counts(items: list, field: str) -> dict:
    """Counts per level. Empty when nothing is actually rated."""
    values = [level(i.get(field)) for i in items]
    counts = {name: values.count(name) for name in LEVELS if name in values}
    return counts if set(counts) - {"Unrated"} else {}


def _style(fig, title, left=20):
    fig.update_layout(title=dict(text=title, font=dict(family="Georgia, serif", size=17)), height=300,
                      margin=dict(l=left, r=30, t=60, b=30), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                      font=dict(color=INK), legend=dict(font=dict(color=MUTED)))
    st.plotly_chart(fig, config={"displayModeBar": False}, theme=None)


def donut(counts: dict, title: str):
    fig = go.Figure(go.Pie(labels=list(counts), values=list(counts.values()), hole=.7, sort=False,
                           marker=dict(colors=[LEVELS[n] for n in counts], line=dict(color="#FFFFFF", width=3)),
                           textinfo="value", textposition="outside",
                           hovertemplate="%{label}: %{value}<extra></extra>"))
    _style(fig, title)


def bars(counts: dict, title: str):
    names = list(counts)[::-1]
    fig = go.Figure(go.Bar(y=names, x=[counts[n] for n in names], orientation="h", width=.5,
                           marker_color=[LEVELS[n] for n in names], text=[counts[n] for n in names],
                           textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{x}<extra></extra>"))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(automargin=True, showline=True, linecolor=LINE, ticksuffix="  ")
    _style(fig, title, left=90)
