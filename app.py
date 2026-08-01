import streamlit as st
import time
from graph.builder import app as insurance_app

st.set_page_config(
    page_title="InsureAssist",
    page_icon="🛡️",
    layout="wide"
)

st.markdown("""
<style>
[data-testid="stSidebar"] > div:first-child {
    padding-top: 1rem;
}
</style>
""", unsafe_allow_html=True)

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── Sidebar ──────────────────────────────────────────────
with st.sidebar:
    st.title("🛡️ InsureAssist")
    st.caption("AI-Powered Insurance Assistant")
    st.divider()

    st.markdown("**Workflow**")
    with st.expander("🔄 Agent Flow"):
        st.markdown("""
🛡️ Guardrail  
↓  
🧭 Supervisor  
↙ ↘  
📄 RAG · 🗄️ SQL  
↘ ↙  
⚖️ Synthesizer  
↓  
✅ Response
        """)

    st.divider()
    st.markdown("**Stack**")
    st.markdown("`LangGraph` `Groq` `ChromaDB` `Supabase` `Streamlit`")
    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption("Built by **Ankur Madhukar**")

# ── Main ─────────────────────────────────────────────────
# Welcome screen
if not st.session_state.messages:
    st.title("🛡️ InsureAssist")
    st.subheader("AI-Powered Insurance Query System")
    st.markdown("""
    What can I help you with?
    - ✅ Policy coverage and terms
    - ✅ Claims status and history  
    - ✅ Settlement amounts
    - ✅ Insurance regulations (IRDAI)
    """)
    st.divider()

# Example queries
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🏥 Personal accident coverage?",
                 use_container_width=True):
        st.session_state.trigger = \
            "What is covered under personal accident insurance?"
with col2:
    if st.button("📋 How many claims pending?",
                 use_container_width=True):
        st.session_state.trigger = "How many claims are pending?"
with col3:
    if st.button("💰 Total approved settlements?",
                 use_container_width=True):
        st.session_state.trigger = \
            "What is the total settlement amount for approved claims?"

st.divider()

# ── Chat history (simple — no metrics) ───────────────────
for msg in st.session_state.messages:
    icon = "👤" if msg["role"] == "user" else "🛡️"
    with st.chat_message(msg["role"], avatar=icon):
        st.write(msg["content"])

# ── Chat input ────────────────────────────────────────────
query = st.chat_input("Ask about policy coverage, claims, IRDAI regulations...")

# Example trigger
if "trigger" in st.session_state:
    query = st.session_state.trigger
    del st.session_state.trigger

if query:
    # User message
    st.session_state.messages.append({
        "role": "user", "content": query
    })
    with st.chat_message("user", avatar="👤"):
        st.write(query)

    # Assistant response
    with st.chat_message("assistant", avatar="🛡️"):

        # Processing with trace
        trace = []
        with st.status("Processing...", expanded=True) as status:
            st.write("🛡️ Validating query...")
            trace.append("🛡️ Guardrail — validating query")

            start = time.time()
            result = insurance_app.invoke({
                "query":        query,
                "is_valid":     False,
                "route":        "",
                "rag_response": None,
                "sql_response": None,
                "final_answer": None,
                "confidence":   0.0,
                "escalated":    False
            })
            elapsed = time.time() - start

            route = result.get("route", "")

            # Build trace
            if result.get("is_valid"):
                trace.append("✅ Guardrail passed")
            else:
                trace.append("❌ Guardrail blocked")

            trace.append(f"🧭 Supervisor routed → {route.upper()}")

            if result.get("rag_response"):
                trace.append("📄 RAG Agent — retrieved 4 documents")
            if result.get("sql_response"):
                trace.append("🗄️ SQL Agent — executed query")
            if result.get("rag_response") or result.get("sql_response"):
                trace.append("⚖️ Synthesizer — combined answers")

            conf = result.get("confidence", 0)
            if result.get("escalated"):
                trace.append(f"⚠️ Confidence {conf:.0%} — escalated")
            else:
                trace.append(f"✅ Confidence {conf:.0%} — approved")

            status.update(label="Complete!", state="complete")

        # Route badge
        badge_fn = {
            "policy":  st.info,
            "claims":  st.success,
            "both":    st.warning,
            "unclear": st.error
        }.get(route, st.info)

        badge_fn(f"Route: {route.upper()}")

        # Metrics
        c1, c2, c3 = st.columns(3)
        conf_color = ("🟢" if conf >= 0.8
                      else "🟡" if conf >= 0.6 else "🔴")
        c1.metric("Confidence", f"{conf_color} {conf:.0%}")
        c2.metric("Latency",    f"{elapsed:.2f}s")
        c3.metric("Escalated",
                  "Yes ⚠️" if result.get("escalated") else "No ✅")

        # Answer
        if result.get("escalated"):
            st.warning("⚠️ " + result["final_answer"])
        else:
            st.markdown("### Answer")
            st.write(result["final_answer"])

        # Tabs
        tab_names = ["🔍 Execution Trace"]
        if result.get("rag_response"):
            tab_names.append("📄 Policy Sources")
        if result.get("sql_response"):
            tab_names.append("🗄️ Claims Data")

        tabs = st.tabs(tab_names)

        # Tab 1 — Execution Trace
        with tabs[0]:
            for step in trace:
                st.markdown(f"- {step}")

        # Tab 2 — RAG Sources
        if result.get("rag_response"):
            with tabs[1]:
                st.write(result["rag_response"])

        # Tab 3 — SQL Results
        if result.get("sql_response"):
            with tabs[-1]:
                st.write(result["sql_response"])

    # Save to history (simple — just text)
    st.session_state.messages.append({
        "role":    "assistant",
        "content": result.get("final_answer", "")
    })
