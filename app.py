"""IntelFlow: Streamlit frontend for the LangGraph workflow in workflow.py."""
import json
import re

import streamlit as st
from langchain_core.callbacks import BaseCallbackHandler

import components as ui
import pdf_reports
import styles

st.set_page_config(page_title="IntelFlow", page_icon="◈", layout="wide", initial_sidebar_state="collapsed")
styles.inject()

PAGES = ["Overview", "New Research", "Research Dashboard", "Research Reports"]
EXAMPLES = [
    "Analyze the Indian EV market for an affordable electric scooter startup.",
    "Analyze the competitive landscape of AI-powered coding assistants.",
    "Explore opportunities in India's AI education market.",
    "Evaluate the market potential of sustainable fashion in India.",
]
ANALYSTS = [
    ("market", "Market Analyst", "Reads the landscape: trends, demand drivers, emerging segments and outlook."),
    ("competitor", "Competitor Analyst", "Maps the players: positioning, strengths, weaknesses and open gaps."),
    ("customer", "Customer Analyst", "Studies the buyer: segments, needs, pain points and decision factors."),
    ("risk", "Risk Analyst", "Stress-tests the idea: market, financial, legal and technical risks."),
]

st.session_state.setdefault("page", "Overview")
st.session_state.setdefault("result", None)


# ---------- callbacks ----------
def go_to(page):
    st.session_state.page = page
    st.session_state.fresh = False


def use_example(key, text):
    st.session_state[key] = text


def submit(key):
    topic = st.session_state.get(key, "").strip()
    if topic:
        st.session_state.pending = topic
    else:
        st.session_state.flash = ("warning", "Enter a research topic to get started.")


# ---------- backend ----------
def friendly_error(exc) -> str:
    text = re.sub(r"gsk_\w+", "[key hidden]", str(exc))
    low, kind = text.lower(), type(exc).__name__
    if isinstance(exc, json.JSONDecodeError):
        return "The model returned dashboard data that was not valid JSON."
    if "authentication" in kind.lower() or "invalid api key" in low or "api_key" in low:
        return "Groq rejected or could not find the API key. Check GROQ_API_KEY in your .env file, then restart."
    if "ratelimit" in kind.lower() or "rate limit" in low or "429" in low:
        return "Groq rate limit reached. Wait a minute and try again."
    if "connection" in kind.lower() or "timeout" in kind.lower():
        return "Could not reach Groq. Check your internet connection and try again."
    return f"{kind}: {text[:300]}"


class CaptureReport(BaseCallbackHandler):
    """Keeps the finished report, so a failure in the later dashboard step does not lose it."""

    report = None

    def on_chain_end(self, outputs, **kwargs):
        if isinstance(outputs, dict) and outputs.get("final_text"):
            self.report = outputs["final_text"]


def analyst_cards():
    return [ui.card(name, text, icon) for icon, name, text in ANALYSTS]


def run_research(topic):
    """Call app.invoke() once. It returns only when the whole graph has finished."""
    # The call blocks the script, so hide what is left of the previous page.
    ui.render('<style>[data-stale="true"]{display:none !important;}</style>')
    ui.header("Analysis in progress", "Four analysts are working in parallel", topic)
    ui.render('<div class="progress"><i></i></div>')
    ui.grid(analyst_cards(), 230)
    ui.render('<p class="muted" style="margin-top:1.2rem">Once all four finish, their findings are combined into a '
              'report and then a dashboard. Results appear when the whole workflow is done, so individual '
              'stages are not tracked here.</p>')
    result, error, capture = {}, None, CaptureReport()
    with st.spinner("Running the research workflow. This can take a minute."):
        try:
            from workflow import app as research_graph  # imported here so setup errors are shown in the UI

            result = research_graph.invoke({"raw_input": topic}, config={"callbacks": [capture]})
        except Exception as exc:  # shown to the user below
            error = friendly_error(exc)

    report = result.get("final_text") or capture.report
    if report:
        st.session_state.result = {"topic": topic, "report": report,
                                   "dashboard": result.get("dashboard_data"), "dashboard_error": error}
        st.session_state.page = "Research Dashboard"
        st.session_state.fresh = True  # show the results transition once
    else:
        st.session_state.flash = ("error", f"Research did not finish. {error or 'No report was returned.'}")
        st.session_state.draft = topic
    st.rerun()


def results_ready():
    result = st.session_state.result
    data = ui.normalise(result["dashboard"])
    failed = bool(result["dashboard_error"])
    ui.render('<div class="reveal">'
              f'<div class="eyebrow">{"Report ready" if failed else "Analysis complete"}</div>'
              f'<div class="hero">{ui.esc(data["dashboard_title"] or "Your research is ready.")}</div>'
              f'<div class="lede">{ui.esc(result["topic"])}</div></div>')
    if failed:
        st.warning("The report is ready, but the dashboard step failed. " + result["dashboard_error"])
    st.write("")
    left, right, _ = st.columns([1, 1, 1.4])
    left.button("Open the dashboard", type="primary", on_click=go_to, args=("Research Dashboard",), width="stretch")
    right.button("Read the report", on_click=go_to, args=("Research Reports",), width="stretch")


def retry_dashboard():
    """Re-run only the dashboard node on the saved report (one API call)."""
    result = st.session_state.result
    try:
        from workflow import dashboard_generator_node

        result["dashboard"] = dashboard_generator_node({"final_text": result["report"]})["dashboard_data"]
        result["dashboard_error"] = None
    except Exception as exc:
        result["dashboard_error"] = friendly_error(exc)


@st.cache_data(show_spinner=False)
def cached_report_pdf(topic, title, report):
    return pdf_reports.report_pdf(topic, title, report)


@st.cache_data(show_spinner=False)
def cached_dashboard_pdf(topic, data):
    return pdf_reports.dashboard_pdf(topic, data)


def pdf_button(label, make, file_name):
    try:
        st.download_button(label, make(), file_name, "application/pdf", icon=":material/download:",
                           width="stretch", on_click="ignore")
    except Exception as exc:
        st.error(f"Could not create the PDF ({type(exc).__name__}).")


def slug(topic):
    return re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")[:50] or "research"


# ---------- pages ----------
def research_panel(key):
    if "draft" in st.session_state:
        st.session_state[key] = st.session_state.pop("draft")
    with st.container(key="panel"):
        st.text_area("What do you want to research?", key=key, height=130, max_chars=1000,
                     placeholder="Name a market, product or decision, and who it is for.")
        st.button("Start Analysis", key=f"{key}_go", type="primary", on_click=submit, args=(key,), width="stretch")
        ui.render('<div class="eyebrow" style="margin-top:.8rem">Sample topics</div>')
        for i, example in enumerate(EXAMPLES):
            st.button(example, key=f"{key}_ex{i}", on_click=use_example, args=(key, example), width="stretch")


def overview():
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        ui.render('<div class="eyebrow">Research &amp; intelligence briefing</div>'
                  '<div class="hero">Understand the market. Find your next move.</div>'
                  '<div class="lede">IntelFlow examines your question from the market, competitor, customer and risk '
                  'angles, then turns the findings into a written report and a decision dashboard.</div>'
                  '<p class="muted" style="margin-top:2rem">Research Smarter. Discover Deeper. Decide Better.</p>')
    with right:
        research_panel("topic_home")
    ui.section("Your analyst desk", "IN PARALLEL")
    ui.grid(analyst_cards(), 230)


def new_research():
    left, right = st.columns([1.6, 1], gap="large")
    with left:
        ui.header("New research", "What decision are you working on?",
                  "A clear market, audience or goal gives sharper results.")
        st.write("")
        research_panel("topic_new")
    with right:
        ui.section("How it works")
        ui.numbered([{"title": "Four analysts", "description": "Market, competitor, customer and risk, all at once."},
                     {"title": "One report", "description": "Their findings are combined and de-duplicated."},
                     {"title": "A dashboard", "description": "The report is organised for quick decisions."}], "title")


def empty_state(what):
    ui.header(what, "Nothing on the desk yet", f"Run a research topic and your {what.lower()} will appear here.")
    st.write("")
    left, _ = st.columns([1, 3])
    left.button("Start a new research", type="primary", on_click=go_to, args=("New Research",), width="stretch")


def dashboard():
    result = st.session_state.result
    if not result:
        return empty_state("Research Dashboard")
    data = ui.normalise(result["dashboard"])
    ui.header("Intelligence briefing", data["dashboard_title"] or "Research findings", result["topic"])

    if not (data["executive_summary"] or any(data[k] for k in ui.LIST_KEYS)):
        st.warning("No dashboard data is available. "
                   + (result["dashboard_error"] or "The model returned an empty or unexpected structure."))
        left, right = st.columns(2)
        left.button("Retry dashboard only", type="primary", on_click=retry_dashboard, width="stretch")
        right.button("Read the full report", on_click=go_to, args=("Research Reports",), width="stretch")
        return

    ui.section("Executive summary")
    left, right = st.columns([1.7, 1], gap="large")
    with left:
        ui.render(f'<div class="summary">{ui.esc(data["executive_summary"] or "No summary was returned.")}</div>')
    with right:
        ui.figures([("Key insights", len(data["key_insights"])),
                    ("Market opportunities", len(data["market_opportunities"])),
                    ("Competitors & alternatives", len(data["competitor_insights"])),
                    ("Identified risks", len(data["risk_overview"]))])

    if data["key_insights"]:
        ui.section("Key insights")
        ui.numbered(data["key_insights"], "title", "importance")

    charts = [c for c in ((ui.bars, ui.level_counts(data["key_insights"], "importance"), "Insights by importance"),
                          (ui.donut, ui.level_counts(data["risk_overview"], "severity"), "Risks by severity")) if c[1]]
    if charts:
        ui.section("Signal overview")
        for column, (draw, counts, title) in zip(st.columns(len(charts)), charts):
            with column:
                draw(counts, title)

    if data["market_opportunities"]:
        ui.section("Market opportunities")
        ui.grid([ui.card(i.get("name"), i.get("description")) for i in data["market_opportunities"]])
    if data["competitor_insights"]:
        ui.section("Competitor intelligence")
        ui.competitor_table(data["competitor_insights"])
    if data["customer_insights"]:
        ui.section("Customer segments")
        ui.grid([ui.card(i.get("title"), i.get("description"), "customer") for i in data["customer_insights"]])
    if data["risk_overview"]:
        ui.section("Risk assessment")
        ui.risk_table(data["risk_overview"])
    if data["strategic_recommendations"]:
        ui.section("Strategic recommendations")
        ui.numbered(data["strategic_recommendations"], "title")

    ui.section("Take it with you")
    left, right = st.columns(2)
    with left:
        pdf_button("Download Dashboard (PDF)", lambda: cached_dashboard_pdf(result["topic"], data),
                   f"intelflow-dashboard-{slug(result['topic'])}.pdf")
    with right:
        title = data["dashboard_title"] or "Research Report"
        pdf_button("Download Research Report (PDF)",
                   lambda: cached_report_pdf(result["topic"], title, result["report"]),
                   f"intelflow-report-{slug(result['topic'])}.pdf")


def report_sections(report: str):
    """Split at level 1 and 2 headings, keeping every line."""
    sections = []
    for part in re.split(r"(?m)^(?=#{1,2}[ \t])", report):
        heading = re.match(r"#{1,2}[ \t]+(.*)", part)
        title = heading[1].strip(" *#") if heading else ""
        body = part[heading.end():] if heading else part
        if title or body.strip():
            sections.append((title, body.strip()))
    return sections


def research_reports():
    result = st.session_state.result
    if not result:
        return empty_state("Research Reports")
    title = ui.normalise(result["dashboard"])["dashboard_title"] or "Research Report"
    ui.header("Research report", title, result["topic"])
    st.write("")
    sections = report_sections(result["report"])
    name = slug(result["topic"])
    rail, reading = st.columns([1.3, 2.8], gap="large")
    with rail:
        pdf_button("Download Research Report (PDF)",
                   lambda: cached_report_pdf(result["topic"], title, result["report"]),
                   f"intelflow-report-{name}.pdf")
        st.download_button("Download Markdown", result["report"], f"intelflow-report-{name}.md", "text/markdown",
                           icon=":material/download:", width="stretch", on_click="ignore")
        links = "".join(f'<a href="#part-{n}" target="_self">{ui.esc(t)}</a>'
                        for n, (t, _) in enumerate(sections) if t)
        ui.render(f'<div class="eyebrow" style="margin-top:1.4rem">Contents</div><div class="toc">{links}</div>')
    with reading:
        for n, (heading, body) in enumerate(sections):
            with st.container(key=f"sec_{n}"):
                if heading:
                    ui.render(f'<div class="heading" id="part-{n}">{ui.esc(heading)}</div>')
                # Escape $ so prices are not read as LaTeX.
                st.markdown(re.sub(r"<br\s*/?>", " ", body).replace("$", "\\$"))


# ---------- layout ----------
pending = st.session_state.pop("pending", None)  # popped first, so a rerun never repeats the call

with st.container(key="topnav"):
    columns = st.columns([2.6, 1, 1.3, 1.7, 1.6], vertical_alignment="center")
    columns[0].markdown(f'<div class="brand"><img alt="" src="{ui.LOGO}">IntelFlow</div>', unsafe_allow_html=True)
    for column, page in zip(columns[1:], PAGES):
        column.button(page, key=f"nav_{page}", on_click=go_to, args=(page,), width="stretch",
                      type="primary" if st.session_state.page == page else "secondary", disabled=bool(pending))

slot = st.empty()  # one slot for the page, so the previous page is cleared while research runs
with slot.container():
    if pending:
        run_research(pending)
    else:
        flash = st.session_state.pop("flash", None)
        if flash:
            getattr(st, flash[0])(flash[1])
        if st.session_state.get("fresh"):
            results_ready()
        else:
            {"Overview": overview, "New Research": new_research,
             "Research Dashboard": dashboard, "Research Reports": research_reports}[st.session_state.page]()
    ui.render('<p class="muted" style="margin-top:3.5rem;border-top:1px solid #E3DDCF;padding-top:1rem">'
              'IntelFlow · AI research and intelligence · LangGraph · Groq · Streamlit</p>')
