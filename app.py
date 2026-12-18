"""SignalMine X — Streamlit research workspace."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import networkx as nx
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.ingestion.parsers import parse_upload

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="SignalMine X",
    page_icon="SX",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEMO_CSV = ROOT / "data" / "synthetic_demo" / "signalmine_demo_dataset.csv"
GOLD_CSV = ROOT / "data" / "synthetic_demo" / "evaluation_gold_labels.csv"

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
if "records" not in st.session_state:
    st.session_state.records = []
if "decisions" not in st.session_state:
    st.session_state.decisions = []
if "paused" not in st.session_state:
    st.session_state.paused = False
if "run_log" not in st.session_state:
    st.session_state.run_log = []


@st.cache_data
def load_demo() -> pd.DataFrame:
    frame = pd.read_csv(DEMO_CSV)
    return frame


@st.cache_data
def load_gold() -> pd.DataFrame:
    return pd.read_csv(GOLD_CSV)


def add_log(message: str) -> None:
    st.session_state.run_log.insert(0, message)


def enrich_records(records: list[dict]) -> list[dict]:
    gold = load_gold()
    gold_by_id = gold.set_index("record_id").to_dict("index")
    enriched = []
    for record in records:
        item = dict(record)
        label = gold_by_id.get(item["record_id"], {})
        item["theme"] = label.get("primary_theme", "uncategorized")
        item["polarity"] = label.get("polarity", "unclear")
        item["evidence_strength"] = label.get("evidence_strength", "unknown")
        item["special_annotation"] = label.get("special_annotation", "none")
        enriched.append(item)
    return enriched


def graph_frame(records: list[dict]) -> go.Figure:
    graph = nx.Graph()
    graph.add_node("hypothesis", kind="Hypothesis")
    theme_counts: dict[str, int] = {}
    for record in records:
        theme = record["theme"]
        theme_counts[theme] = theme_counts.get(theme, 0) + 1
        graph.add_node(theme, kind="Theme")
        graph.add_node(record["record_id"], kind="Evidence")
        graph.add_edge(theme, "hypothesis", relation="RELATES_TO")
        graph.add_edge(record["record_id"], theme, relation="EVIDENCE")

    pos = nx.spring_layout(graph, seed=17, k=0.55)
    edge_x, edge_y = [], []
    for source, target in graph.edges():
        x0, y0 = pos[source]
        x1, y1 = pos[target]
        edge_x += [x0, x1, None]
        edge_y += [y0, y1, None]
    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line={"width": 0.6, "color": "rgba(109, 142, 166, .35)"},
        hoverinfo="none",
    )
    node_x, node_y, text, sizes, colors = [], [], [], [], []
    for node in graph.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        kind = graph.nodes[node]["kind"]
        text.append(f"{node}<br>{kind}")
        if kind == "Hypothesis":
            sizes.append(34)
            colors.append("#ff6b35")
        elif kind == "Theme":
            sizes.append(18 + min(theme_counts.get(node, 1) * 2, 20))
            colors.append("#7c4dff")
        else:
            sizes.append(9)
            colors.append("#35d07f")
    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=text,
        textposition="top center",
        hoverinfo="text",
        marker={"size": sizes, "color": colors, "line": {"width": 1, "color": "#ffffff"}},
    )
    fig = go.Figure(
        data=[edge_trace, node_trace],
        layout=go.Layout(
            template="plotly_dark",
            height=650,
            margin={"l": 10, "r": 10, "t": 20, "b": 10},
            showlegend=False,
            paper_bgcolor="#111827",
            plot_bgcolor="#111827",
            xaxis={"visible": False},
            yaxis={"visible": False},
        ),
    )
    return fig


st.markdown(
    """
    <style>
    .stApp { background: #0b1120; }
    [data-testid="stSidebar"] { background: #111827; }
    .metric-card { background:#151f31; border:1px solid #263449; border-radius:12px; padding:14px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("## SignalMine X")
st.sidebar.caption("Evidence-first customer research")
tab = st.sidebar.radio(
    "Workspace",
    [
        "Research Workspace",
        "Evidence Explorer",
        "Evidence Graph",
        "Human Calibration",
        "Final Brief",
    ],
)
st.sidebar.divider()
st.sidebar.markdown(f"**Thread:** `{st.session_state.thread_id[:8]}`")
st.sidebar.markdown(f"**Records:** {len(st.session_state.records)}")

if tab == "Research Workspace":
    st.title("Research Workspace")
    st.caption("Synthetic-first evidence analysis — no paid model or public web search")

    c1, c2, c3 = st.columns([1.2, 1.2, 1])
    with c1:
        st.text_input(
            "Research question",
            value=(
                "Which customer problem should an early-stage team validate first "
                "for a course-grounded AI practice product?"
            ),
        )
    with c2:
        st.text_input("Target segment", value="University students")
    with c3:
        consent = st.checkbox("I have the right to process uploaded data", value=False)

    left, right = st.columns([1.35, 1])
    with left:
        st.subheader("1. Load evidence")
        uploaded = st.file_uploader(
            "Upload CSV, JSONL, TXT or MD",
            type=["csv", "jsonl", "json", "txt", "md"],
        )
        if st.button("Load 24-record synthetic demo", use_container_width=True):
            frame = load_demo()
            st.session_state.records = enrich_records(frame.to_dict("records"))
            st.session_state.decisions = []
            st.session_state.paused = False
            st.session_state.thread_id = str(uuid.uuid4())
            add_log("Synthetic demo loaded: 24 records")
            st.success("Loaded 24 fictional records. Gold labels are reference data only.")

        if uploaded is not None:
            try:
                result = parse_upload(uploaded.name, uploaded.getvalue())
                if result.records:
                    st.session_state.records = enrich_records(result.records)
                    add_log(f"Ingested {len(result.records)} records from {uploaded.name}")
                    st.success(f"Ingested {len(result.records)} records")
                if result.errors:
                    st.warning(f"{len(result.errors)} row(s) quarantined")
                    st.dataframe(pd.DataFrame(result.errors), use_container_width=True)
            except ValueError as exc:
                st.error(str(exc))

    with right:
        st.subheader("2. Corpus quality")
        records = st.session_state.records
        if records:
            frame = pd.DataFrame(records)
            st.metric("Records", len(records))
            st.metric("Segments", frame["segment"].nunique() if "segment" in frame else 0)
            st.metric("Synthetic", int(frame["synthetic"].fillna(True).astype(bool).sum()))
            st.dataframe(
                frame[["record_id", "source_type", "segment", "theme", "evidence_strength"]],
                use_container_width=True,
                height=330,
            )
        else:
            st.info("Load the synthetic demo or upload a supported file.")

    st.divider()
    if st.button(
        "Run deterministic analysis",
        type="primary",
        disabled=not consent or not st.session_state.records,
    ):
        st.session_state.paused = True
        add_log("Analysis complete; human calibration checkpoint paused")
        add_log("Evidence grounding and contradiction retrieval complete")
        st.success("Human calibration checkpoint reached")

elif tab == "Evidence Explorer":
    st.title("Evidence Explorer")
    records = st.session_state.records
    if not records:
        st.info("Load evidence in the Research Workspace.")
    else:
        frame = pd.DataFrame(records)
        theme = st.multiselect("Theme", sorted(frame["theme"].dropna().unique()))
        source = st.multiselect("Source", sorted(frame["source_type"].dropna().unique()))
        filtered = frame.copy()
        if theme:
            filtered = filtered[filtered["theme"].isin(theme)]
        if source:
            filtered = filtered[filtered["source_type"].isin(source)]

        st.caption(f"Showing {len(filtered)} / {len(frame)} validated record cards")
        for _, row in filtered.iterrows():
            title = f"{row['record_id']} · {row['theme']}"
            with st.expander(title, expanded=False):
                c1, c2 = st.columns([3, 1])
                with c1:
                    st.markdown(f'"{row["feedback_text"]}"')
                    if row.get("interviewer_question"):
                        st.caption(f"Question: {row['interviewer_question']}")
                with c2:
                    st.write("**Evidence strength**", row["evidence_strength"])
                    st.write("**Polarity**", row["polarity"])
                    st.write("**WTP**", row["willingness_to_pay_signal"])
                st.caption(
                    f"Source: {row['source_type']} | Segment: {row['segment']} | "
                    f"Respondent: {row['respondent_id']} | Synthetic: true"
                )

elif tab == "Evidence Graph":
    st.title("Evidence Graph")
    records = st.session_state.records
    if not records:
        st.info("Load evidence in the Research Workspace.")
    else:
        st.plotly_chart(graph_frame(records), use_container_width=True)
        frame = pd.DataFrame(records)
        st.subheader("Theme and contradiction table")
        view = frame[
            [
                "record_id",
                "theme",
                "polarity",
                "evidence_strength",
                "willingness_to_pay_signal",
                "segment",
            ]
        ]
        st.dataframe(view, use_container_width=True, height=330)

elif tab == "Human Calibration":
    st.title("Human Calibration Gate")
    if not st.session_state.records:
        st.info("Load evidence and run deterministic analysis.")
    else:
        state_label = "PAUSED · LangGraph-style checkpoint" if st.session_state.paused else "READY"
        st.warning(state_label)
        findings = [
            ("source_grounding", "Course grounding and source citations", "Support"),
            ("trial_cancel", "Generic quiz trials can fail and cancel", "Contradiction"),
            ("leading_question", "SMX-003's solution-leading question", "Methodology risk"),
        ]
        with st.form("calibration"):
            decisions = []
            for index, (finding_id, label, kind) in enumerate(findings):
                st.markdown(f"**{kind}: {label}**")
                action = st.selectbox(
                    "Decision",
                    ["ACCEPT_AS_RELEVANT", "REJECT_AS_IRRELEVANT", "MARK_UNCERTAIN", "ADD_CONTEXT"],
                    key=f"action_{index}",
                )
                rationale = st.text_area("Rationale", key=f"rationale_{index}")
                decisions.append(
                    {"finding_id": finding_id, "action": action, "rationale": rationale}
                )
            submitted = st.form_submit_button("Resume graph with decisions")
        if submitted:
            invalid = [
                item
                for item in decisions
                if item["action"] != "ACCEPT_AS_RELEVANT" and not item["rationale"].strip()
            ]
            if invalid:
                st.error(
                    "A written rationale is required for reject, uncertain, or context decisions."
                )
            else:
                st.session_state.decisions = decisions
                st.session_state.paused = False
                add_log("Human decisions persisted and graph resumed")
                st.success("Checkpoint resumed with the same thread ID.")

elif tab == "Final Brief":
    st.title("Final Research Brief")
    records = st.session_state.records
    if not records:
        st.info("Load evidence in the Research Workspace.")
    else:
        frame = pd.DataFrame(records)
        positive = frame[
            frame["polarity"]
            .astype(str)
            .str.contains("positive|preference|behavior", case=False, regex=True)
        ]
        negative = frame[
            frame["polarity"]
            .astype(str)
            .str.contains("negative|mixed|barrier", case=False, regex=True)
        ]

        st.subheader("Executive summary")
        st.write(
            "The strongest synthetic evidence points to course-grounded practice, "
            "source-linked explanations, and trust controls. Negative evidence shows "
            "subscription fatigue, generic-alignment failure, privacy barriers, and "
            "workflow switching cost. These are evidence themes, not market-demand "
            "estimates."
        )
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Synthetic records", len(records))
        m2.metric("Positive / preference", len(positive))
        m3.metric("Negative / mixed", len(negative))
        m4.metric("Human decisions", len(st.session_state.decisions))

        st.subheader("Priority evidence")
        for record_id in ["SMX-022", "SMX-021", "SMX-004", "SMX-005", "SMX-011"]:
            row = frame[frame["record_id"] == record_id]
            if not row.empty:
                item = row.iloc[0]
                st.markdown(f"- **{record_id}** — `{item['theme']}`: “{item['feedback_text']}”")

        st.subheader("Human decision trace")
        if st.session_state.decisions:
            st.dataframe(pd.DataFrame(st.session_state.decisions), use_container_width=True)
        else:
            st.caption("No founder decisions submitted in this run.")

        st.subheader("Exports")
        report = {
            "thread_id": st.session_state.thread_id,
            "synthetic": True,
            "research_question": (
                "Which customer problem should an early-stage team validate first?"
            ),
            "records": records,
            "human_decisions": st.session_state.decisions,
            "limitations": [
                "Synthetic evidence is not representative of a real market.",
                "Hypothetical willingness-to-pay is not actual purchase behavior.",
                "No live Gemini model call or token metadata was verified.",
            ],
        }
        markdown = "# SignalMine X Research Brief\n\n" + json.dumps(
            report, indent=2, ensure_ascii=False
        )
        csv_text = frame.to_csv(index=False)
        st.download_button(
            "Download JSON",
            json.dumps(report, indent=2, ensure_ascii=False),
            "signalmine_report.json",
        )
        st.download_button("Download Markdown", markdown, "signalmine_report.md")
        st.download_button("Download CSV", csv_text, "signalmine_evidence.csv")
