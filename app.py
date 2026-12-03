"""Single-page Streamlit UI for ontology-backed CloudAdvisor assessments."""

from __future__ import annotations

import base64
import html
import json
import re
from pathlib import Path

import streamlit as st

from reasoning import (
    ADDITIONAL_FACTS,
    APPLICATION_FACTS,
    DATABASE_FACTS,
    ReasoningError,
    analyze_project,
)


ROOT = Path(__file__).resolve().parent
AWS_ICON_FILES = {
    "AmazonEC2": "amazon-ec2.svg",
    "AmazonECSWithAWSFargate": "amazon-ecs.svg",
    "AWSLambda": "aws-lambda.svg",
    "AmazonS3": "amazon-s3.svg",
    "AmazonRDS": "amazon-rds.svg",
    "AmazonDynamoDB": "amazon-dynamodb.svg",
    "AmazonCloudFront": "amazon-cloudfront.svg",
    "ElasticLoadBalancing": "elastic-load-balancing.svg",
}
CLASS_FACTS = {
    "StaticWebsite": [APPLICATION_FACTS["Static Website"]],
    "ContainerizedApplication": [APPLICATION_FACTS["Containerized Application"]],
    "EventDrivenApplication": [APPLICATION_FACTS["Event-driven Application"]],
    "VirtualServerApplication": [APPLICATION_FACTS["Application requiring OS control"]],
    "RelationalDatabaseApplication": [DATABASE_FACTS["Relational Database"]],
    "KeyValueDatabaseApplication": [DATABASE_FACTS["Key-value Database"]],
    "ObjectStorageApplication": [ADDITIONAL_FACTS["Object Storage"]],
    "GlobalContentDeliveryApplication": [ADDITIONAL_FACTS["Global Content Delivery"]],
    "LoadBalancedApplication": [
        ADDITIONAL_FACTS["Load Balancing"],
        APPLICATION_FACTS["Containerized Application"],
        APPLICATION_FACTS["Application requiring OS control"],
    ],
}
CATEGORY_ORDER = ["Compute", "Networking", "Database", "Storage"]
CATEGORY_DETAILS = {
    "Compute": "Application execution and container workloads",
    "Networking": "Traffic and content delivery services",
    "Database": "Managed data services",
    "Storage": "Object and static file storage",
}


def _svg_data_uri(path: Path) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def _service_icon(service_id: str) -> tuple[str, str]:
    filename = AWS_ICON_FILES.get(service_id)
    if not filename:
        return "", "AWS icon unavailable"
    path = ROOT / "assets" / "icons" / "aws" / filename
    if not path.is_file():
        return "", "AWS icon unavailable"
    return _svg_data_uri(path), "Official AWS Architecture Icon"


def _friendly_class(class_name: str) -> str:
    words = re.sub(r"(?<!^)(?=[A-Z])", " ", class_name).replace(" Application", "")
    return words.strip()


def _reason_path(service: dict, facts: list[dict]) -> str:
    by_id = {fact["id"]: fact["label"] for fact in facts}
    paths = []
    for class_name in service["supporting_classifications"]:
        selected_labels = [by_id[fact_id] for fact_id in CLASS_FACTS.get(class_name, []) if fact_id in by_id]
        if selected_labels:
            paths.append(
                f"{' + '.join(selected_labels)} → {class_name} → {service['name']}"
            )
    return "\n".join(paths) or f"Current asserted facts → {service['supporting_classifications'][0]} → {service['name']}"


def _architecture_markup(project_name: str, services: list[dict]) -> str:
    if not services:
        return (
            '<div class="arch-empty"><span class="arch-empty-icon">→</span>'
            '<strong>No service recommendations are currently entailed.</strong>'
            '<span>Known requirements remain open-world facts; missing facts do not mean false.</span></div>'
        )

    grouped: dict[str, list[dict]] = {}
    for service in services:
        grouped.setdefault(service["category"], []).append(service)
    categories = [name for name in CATEGORY_ORDER if name in grouped]
    categories.extend(name for name in grouped if name not in CATEGORY_ORDER)
    group_markup = []
    for category in categories:
        nodes = []
        for service in grouped[category]:
            icon, _ = _service_icon(service["id"])
            icon_markup = f'<img src="{icon}" alt="" aria-hidden="true">' if icon else '<span class="icon-missing">Icon unavailable</span>'
            nodes.append(
                f'<div class="arch-service">{icon_markup}'
                f'<span>{html.escape(service["name"])}</span></div>'
            )
        group_markup.append(
            f'<section class="arch-group"><div class="arch-group-heading">'
            f'<strong>{html.escape(category)}</strong>'
            f'<span>{html.escape(CATEGORY_DETAILS.get(category, "Recommended services"))}</span>'
            f'</div><div class="arch-service-list">{"".join(nodes)}</div></section>'
        )
    return (
        '<div class="arch-diagram" role="img" aria-label="Conceptual service recommendation diagram">'
        f'<div class="arch-project"><span class="arch-project-icon">◇</span>'
        f'<span><strong>{html.escape(project_name)}</strong><small>Application requirements</small></span></div>'
        '<div class="arch-down" aria-hidden="true"><span></span><b>↓</b></div>'
        '<div class="arch-result-label">HermiT-inferred AWS service recommendations</div>'
        f'<div class="arch-grid">{"".join(group_markup)}</div></div>'
    )


st.set_page_config(
    page_title="CloudAdvisor AI",
    page_icon=str(ROOT / "assets" / "branding" / "cloudadvisor-mark.svg"),
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
:root {
  --blue:#2563EB; --blue-dark:#1D4ED8; --ink:#0F172A; --muted:#64748B;
  --background:#F8FAFC; --surface:#FFFFFF; --border:#E2E8F0;
  --success:#16A34A; --warning:#D97706; --danger:#DC2626;
}
.stApp { background:var(--background); color:var(--ink); font-family:Inter,"Segoe UI",Arial,sans-serif; }
[data-testid="stHeader"] { background:transparent; }
.block-container { max-width:1210px; padding-top:1.55rem; padding-bottom:2.5rem; }
h1,h2,h3,p,span,div,label { font-family:Inter,"Segoe UI",Arial,sans-serif; }
.brand { display:flex; align-items:center; justify-content:space-between; gap:1rem; margin:0 0 1.35rem; }
.brand-left { display:flex; align-items:center; gap:15px; min-width:0; }
.brand-mark { width:54px;height:54px;flex:none;display:block; }
.brand-name { color:var(--ink);font-size:25px;font-weight:760;letter-spacing:-.035em;line-height:1.15; }
.brand-subtitle { color:var(--muted);font-size:14px;margin-top:5px; }
.engine-badge { display:flex;align-items:center;gap:8px;background:#EFF6FF;border:1px solid #DBEAFE;border-radius:999px;color:#1E40AF;padding:9px 13px;font-size:12px;font-weight:650;white-space:nowrap; }
.engine-dot { display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--success);box-shadow:0 0 0 3px #DCFCE7; }
.section-head { color:var(--ink);font-size:19px;font-weight:730;letter-spacing:-.02em;margin:0; }
.section-copy { color:var(--muted);font-size:13px;line-height:1.55;margin:.32rem 0 1rem; }
[data-testid="stVerticalBlockBorderWrapper"] { background:var(--surface);border-color:var(--border);border-radius:18px;box-shadow:0 7px 25px rgba(15,23,42,.045); }
[data-testid="stTextInput"] label,[data-testid="stSelectbox"] label,[data-testid="stCheckbox"] label { color:#334155;font-weight:620; }
[data-testid="stTextInput"] input,[data-testid="stSelectbox"] [data-baseweb="select"] > div { border-radius:10px; }
[data-testid="stCheckbox"] { background:#F8FAFC;border:1px solid var(--border);border-radius:12px;padding:.7rem .8rem;height:100%; }
[data-testid="stCheckbox"] label { font-size:13px; }
.requirement-help { color:var(--muted);font-size:12px;line-height:1.4;padding:0 .8rem .55rem; }
.unsupported-note { border-left:3px solid var(--warning);background:#FFFBEB;border-radius:7px;color:#92400E;padding:9px 12px;font-size:12px;margin:.35rem 0 .8rem; }
div.stButton > button[kind="primary"] { background:var(--blue);border:1px solid var(--blue);border-radius:10px;color:#fff;font-weight:700;min-height:44px;padding:.55rem 1.2rem;transition:background .15s ease,border-color .15s ease,box-shadow .15s ease; }
div.stButton > button[kind="primary"]:hover { background:var(--blue-dark);border-color:var(--blue-dark);box-shadow:0 4px 12px rgba(37,99,235,.2); }
div.stButton > button[kind="primary"]:focus-visible { outline:3px solid #93C5FD;outline-offset:2px; }
div.stButton > button[kind="primary"]:disabled { opacity:.62;cursor:not-allowed; }
.state-banner { background:#EFF6FF;border:1px solid #BFDBFE;color:#1E40AF;padding:12px 15px;border-radius:11px;margin:.6rem 0 1rem;font-size:13px; }
.count-pill { display:inline-flex;align-items:center;gap:7px;background:#ECFDF5;border:1px solid #BBF7D0;color:#166534;border-radius:999px;padding:6px 11px;font-size:12px;font-weight:700; }
.recommendation-card { background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:17px 17px 15px;min-height:248px;height:100%;box-shadow:0 5px 18px rgba(15,23,42,.045);display:flex;flex-direction:column; }
.rec-top { display:flex;align-items:flex-start;gap:13px; }
.rec-icon { width:58px;height:58px;flex:none;object-fit:contain;background:#F8FAFC;border:1px solid #F1F5F9;border-radius:13px;padding:6px; }
.rec-icon-fallback { width:58px;height:58px;flex:none;display:grid;place-items:center;background:#F8FAFC;border:1px solid #F1F5F9;border-radius:13px;color:var(--muted);font-size:10px;text-align:center; }
.rec-name { color:var(--ink);font-size:16px;font-weight:710;line-height:1.3;margin-top:2px; }
.rec-category { display:inline-flex;margin-top:7px;background:#EFF6FF;border-radius:99px;color:#1D4ED8;padding:4px 9px;font-size:10px;font-weight:750;letter-spacing:.045em;text-transform:uppercase; }
.rec-description { color:#475569;font-size:13px;line-height:1.45;margin:13px 0 10px;min-height:38px; }
.rec-reason { border-top:1px solid #F1F5F9;padding-top:10px;margin-top:auto;color:#475569;font-size:12px;line-height:1.45; }
.rec-reason b { display:block;color:#334155;font-size:11px;margin-bottom:4px; }
.arch-shell { background:#fff;border:1px solid var(--border);border-radius:17px;padding:20px;box-shadow:0 5px 18px rgba(15,23,42,.035); }
.arch-diagram { padding:7px 0 2px; }
.arch-project { width:min(100%,350px);margin:0 auto;display:flex;align-items:center;gap:12px;background:#F8FAFC;border:1px solid #CBD5E1;border-radius:13px;padding:12px 16px;color:var(--ink); }
.arch-project-icon { width:36px;height:36px;display:grid;place-items:center;border-radius:10px;background:#DBEAFE;color:var(--blue-dark);font-size:23px;font-weight:700; }
.arch-project strong { display:block;font-size:14px;overflow-wrap:anywhere; }
.arch-project small { display:block;color:var(--muted);font-size:11px;margin-top:2px; }
.arch-down { display:flex;flex-direction:column;align-items:center;height:37px;color:#94A3B8;line-height:1; }
.arch-down span { height:20px;border-left:2px solid #CBD5E1; }
.arch-down b { color:var(--blue);font-size:17px; }
.arch-result-label { color:#334155;text-align:center;font-size:12px;font-weight:680;margin:0 0 13px; }
.arch-grid { display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,225px),1fr));gap:12px; }
.arch-group { background:#FBFDFF;border:1px solid var(--border);border-radius:13px;overflow:hidden;min-width:0; }
.arch-group-heading { background:#F1F5F9;border-bottom:1px solid var(--border);padding:9px 12px; }
.arch-group-heading strong { display:block;color:#1E293B;font-size:12px; }
.arch-group-heading span { display:block;color:var(--muted);font-size:10px;margin-top:2px;line-height:1.35; }
.arch-service-list { display:grid;gap:0; }
.arch-service { display:flex;align-items:center;gap:10px;min-height:58px;padding:8px 11px;border-bottom:1px solid #F1F5F9;color:#1E293B;font-size:12px;font-weight:610;overflow-wrap:anywhere; }
.arch-service:last-child { border-bottom:0; }
.arch-service img { width:40px;height:40px;flex:none;object-fit:contain; }
.icon-missing { color:var(--warning);font-size:10px; }
.arch-disclaimer { color:#64748B;font-size:11px;line-height:1.5;margin:11px 1px 0; }
.arch-empty { display:grid;justify-items:center;text-align:center;gap:5px;color:#475569;padding:20px; }
.arch-empty-icon { width:38px;height:38px;display:grid;place-items:center;border-radius:12px;background:#F1F5F9;color:#64748B;font-size:22px; }
.stage { background:#fff;border:1px solid var(--border);border-radius:15px;padding:16px 18px;margin:10px 0; }
.stage-head { display:flex;align-items:center;gap:10px;color:var(--ink);font-size:14px;font-weight:720;margin-bottom:11px; }
.stage-number { width:26px;height:26px;display:grid;place-items:center;border-radius:8px;background:#DBEAFE;color:#1D4ED8;font-size:12px;font-weight:800; }
.fact-grid,.class-grid,.logic-grid { display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:9px; }
.fact-card { border:1px solid var(--border);background:#F8FAFC;border-radius:10px;padding:10px 12px;color:#334155;font-size:12px; }
.class-card { display:flex;flex-direction:column;gap:4px;border:1px solid #DBEAFE;background:#F8FBFF;border-radius:10px;padding:10px 12px;min-width:0; }
.class-card strong { color:#1E3A8A;font-size:12px; }
.class-card code { color:#64748B;font-size:10px;overflow-wrap:anywhere; }
.logic-card { border:1px solid var(--border);border-radius:11px;padding:11px 12px;min-width:0; }
.logic-flow { color:#1E293B;font-size:12px;font-weight:650;line-height:1.55;overflow-wrap:anywhere; }
.logic-flow span { color:var(--blue-dark); }
.logic-axiom { border-top:1px solid #F1F5F9;margin-top:8px;padding-top:7px;color:#64748B;font-size:10px;line-height:1.45;overflow-wrap:anywhere; }
.empty-note { background:#FFFBEB;border:1px solid #FDE68A;color:#92400E;border-radius:12px;padding:13px 15px;font-size:13px;line-height:1.5; }
.footer { border-top:1px solid var(--border);margin-top:26px;padding:16px 2px 0;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;color:#64748B;font-size:11px; }
.footer strong { color:#334155; }
@media(max-width:760px) {
  .block-container { padding:1.1rem .9rem 2rem; }
  .brand { align-items:flex-start;flex-direction:column;gap:10px; }
  .brand-name { font-size:22px; }
  .engine-badge { font-size:11px;padding:7px 10px; }
  .arch-shell { padding:14px; }
}
</style>
""", unsafe_allow_html=True)

brand_icon = _svg_data_uri(ROOT / "assets" / "branding" / "cloudadvisor-mark.svg")
st.markdown(f"""
<header class="brand">
  <div class="brand-left">
    <img class="brand-mark" src="{brand_icon}" alt="CloudAdvisor AI mark">
    <div><div class="brand-name">CloudAdvisor AI</div>
      <div class="brand-subtitle">Intelligent Cloud Service Recommendation System</div></div>
  </div>
  <div class="engine-badge"><span class="engine-dot"></span>OWL Ontology <span aria-hidden="true">·</span> HermiT Reasoning</div>
</header>
""", unsafe_allow_html=True)

busy = bool(st.session_state.get("reasoning_running", False))
with st.container(border=True):
    st.markdown('<div class="section-head">Project configuration</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-copy">Describe your application and its known requirements. Recommendations are inferred from the CloudAdvisor OWL ontology.</div>', unsafe_allow_html=True)
    left, right = st.columns(2, gap="large")
    with left:
        project_name = st.text_input("Project Name", value="My Cloud Project", max_chars=80,
                                     help="A display name for this assessment.")
        application_type = st.selectbox("Application Type", [
            "Static Website", "Containerized Application", "Event-driven Application",
            "Application requiring OS control",
        ], help="Choose the primary workload requirement.")
    with right:
        database_type = st.selectbox("Database Type", [
            "No Database", "Relational Database", "Key-value Database",
        ], help="Select a database requirement if the project has one.")
        st.markdown('<div class="section-copy" style="margin-bottom:.55rem"><strong>Additional Requirements</strong><br>Choose any needs that apply.</div>', unsafe_allow_html=True)
        req_cols = st.columns(2, gap="small")
        with req_cols[0]:
            object_storage = st.checkbox("Object Storage", key="req_object_storage")
            st.markdown('<div class="requirement-help">Store static assets or application files.</div>', unsafe_allow_html=True)
        with req_cols[1]:
            global_delivery = st.checkbox("Global Content Delivery", key="req_global_delivery")
            st.markdown('<div class="requirement-help">Distribute content to global users.</div>', unsafe_allow_html=True)
        req_load_column, _ = st.columns(2, gap="small")
        with req_load_column:
            load_balancing = st.checkbox("Load Balancing", key="req_load_balancing")
            st.markdown('<div class="requirement-help">Distribute incoming workload traffic.</div>', unsafe_allow_html=True)

    if load_balancing and application_type not in ("Containerized Application", "Application requiring OS control"):
        st.markdown('<div class="unsupported-note">The current academic ontology recommends load balancing only for containerized or OS-control workloads. This selection may not produce an Elastic Load Balancing inference.</div>', unsafe_allow_html=True)

    additional_requirements = []
    if object_storage:
        additional_requirements.append("Object Storage")
    if global_delivery:
        additional_requirements.append("Global Content Delivery")
    if load_balancing:
        additional_requirements.append("Load Balancing")

    current_signature = json.dumps(
        [project_name.strip(), application_type, database_type, sorted(additional_requirements)],
        ensure_ascii=False,
    )
    if st.button("Analyze Project", type="primary", icon=":material/psychology:", disabled=busy):
        st.session_state["pending_assessment"] = {
            "project_name": project_name,
            "application_type": application_type,
            "database_type": database_type,
            "additional_requirements": additional_requirements,
            "signature": current_signature,
        }
        st.session_state["reasoning_running"] = True
        st.rerun()

if st.session_state.get("reasoning_running"):
    pending = st.session_state["pending_assessment"]
    try:
        with st.spinner("Analyzing project requirements… Running ontology reasoning with HermiT."):
            result = analyze_project(
                pending["project_name"],
                pending["application_type"],
                pending["database_type"],
                pending["additional_requirements"],
            )
        st.session_state["assessment"] = result
        st.session_state["assessment_signature"] = pending["signature"]
        st.session_state.pop("assessment_error", None)
    except ReasoningError as exc:
        st.session_state.pop("assessment", None)
        st.session_state.pop("assessment_signature", None)
        st.session_state["assessment_error"] = str(exc)
    finally:
        st.session_state["reasoning_running"] = False
        st.session_state.pop("pending_assessment", None)
    st.rerun()

if st.session_state.get("assessment_error"):
    st.error(f"Analysis could not be completed. Check the local Java and ontology setup, then retry. Details: {st.session_state['assessment_error']}")

assessment = st.session_state.get("assessment")
if assessment and st.session_state.get("assessment_signature") != current_signature:
    st.markdown('<div class="state-banner"><strong>Showing the previous assessment.</strong> Your current configuration has changed; choose Analyze Project to replace it with fresh reasoning.</div>', unsafe_allow_html=True)

if not assessment:
    st.markdown("""
    <section class="stage">
      <div class="stage-head"><span class="stage-number">✦</span>Start with your project requirements</div>
      <div class="section-copy" style="margin:0">Choose an application type, add any known database and service needs, then analyze. CloudAdvisor will run the actual HermiT reasoner and show only recommendations entailed by the ontology.</div>
      <div class="section-copy" style="margin:.65rem 0 0">This educational model uses open-world reasoning: an unselected requirement is unknown, not false. No AWS resources are created.</div>
    </section>
    """, unsafe_allow_html=True)
else:
    services = assessment["services"]
    st.markdown(f'<div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin:1.15rem 0 .55rem"><div class="section-head">Recommended Services</div><span class="count-pill">{len(services)} inferred {"service" if len(services) == 1 else "services"}</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-copy">Each card is generated from a named <code>recommendedService</code> relationship retrieved after HermiT reasoning.</div>', unsafe_allow_html=True)

    if services:
        card_columns = st.columns(3, gap="medium")
        for index, service in enumerate(services):
            icon_data, icon_alt = _service_icon(service["id"])
            icon_html = (
                f'<img class="rec-icon" src="{icon_data}" alt="{html.escape(icon_alt)}">'
                if icon_data else '<div class="rec-icon-fallback">Icon unavailable</div>'
            )
            reason = _reason_path(service, assessment["asserted_requirements"])
            content = f"""
            <article class="recommendation-card">
              <div class="rec-top">{icon_html}<div>
                <div class="rec-name">{html.escape(service['name'])}</div>
                <span class="rec-category">{html.escape(service['category'])}</span>
              </div></div>
              <div class="rec-description">{html.escape(service['description'])}</div>
              <div class="rec-reason"><b>Why it was recommended</b>{html.escape(reason)}</div>
            </article>
            """
            with card_columns[index % 3]:
                st.markdown(content, unsafe_allow_html=True)
    else:
        st.markdown('<div class="empty-note"><strong>No supported recommendations yet.</strong> The current ontology does not entail a service recommendation for these facts. Missing information is unknown under the Open World Assumption, not evidence that a service is unsuitable.</div>', unsafe_allow_html=True)

    st.markdown('<div style="margin:1.45rem 0 .6rem"><div class="section-head">Conceptual Service Architecture</div><div class="section-copy">Services are grouped by their ontology categories. The connector represents recommendation from the application assessment, not a reasoner-inferred network path.</div></div>', unsafe_allow_html=True)
    st.markdown(f'<section class="arch-shell">{_architecture_markup(assessment["project_name"], services)}<div class="arch-disclaimer">Conceptual service architecture — not a production-ready AWS deployment design. It does not guarantee security, availability, scalability, or correct production configuration.</div></section>', unsafe_allow_html=True)

    st.markdown('<div style="margin:1.45rem 0 .6rem"><div class="section-head">AI Reasoning Explanation</div><div class="section-copy">Follow the asserted facts through inferred classifications to the actual recommendedService links. Explanatory text is derived from the ontology evidence but is not a formal HermiT justification trace.</div></div>', unsafe_allow_html=True)
    facts = assessment["asserted_requirements"]
    fact_markup = "".join(f'<div class="fact-card">✓ &nbsp;{html.escape(fact["label"])}</div>' for fact in facts)
    st.markdown(f'<section class="stage"><div class="stage-head"><span class="stage-number">1</span>Asserted Facts</div><div class="fact-grid">{fact_markup}</div></section>', unsafe_allow_html=True)

    if assessment["classifications"]:
        class_markup = "".join(
            f'<div class="class-card"><strong>{html.escape(_friendly_class(name))}</strong><code>{html.escape(name)}</code></div>'
            for name in assessment["classifications"]
        )
    else:
        class_markup = '<div class="fact-card">No supported named application classification was inferred.</div>'
    st.markdown(f'<section class="stage"><div class="stage-head"><span class="stage-number">2</span>Inferred Classifications</div><div class="class-grid">{class_markup}</div></section>', unsafe_allow_html=True)

    if services:
        logic_items = []
        for service in services:
            path = _reason_path(service, facts).splitlines()
            flow_markup = "<br>".join(html.escape(line).replace(" → ", " <span>→</span> ") for line in path)
            logic_items.append(f'<div class="logic-card"><div class="logic-flow">{flow_markup}</div><div class="logic-axiom">OWL axiom: <code>{html.escape(", ".join(service["supporting_classifications"]))} ⊑ recommendedService value {service["id"]}</code></div></div>')
        logic_markup = "".join(logic_items)
    else:
        logic_markup = '<div class="empty-note">No recommendation axiom matched the current inferred classifications.</div>'
    st.markdown(f'<section class="stage"><div class="stage-head"><span class="stage-number">3</span>Logical Axioms and Recommendations</div><div class="logic-grid">{logic_markup}</div></section>', unsafe_allow_html=True)

st.markdown("""
<footer class="footer">
  <span><strong>CloudAdvisor AI</strong> · Powered by OWL Ontology and HermiT Reasoning</span>
  <span>Academic project for Fundamentals of AI — CF321</span>
  <span>Educational cloud recommendation system · No production deployment guidance</span>
</footer>
""", unsafe_allow_html=True)
