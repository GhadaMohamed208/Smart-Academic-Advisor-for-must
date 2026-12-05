import pandas as pd
import plotly.express as px
import streamlit as st
from ..modules.program_advisor import recommend

def render(kb):
    st.title("Program Advisor")
    st.info("This is academic guidance only. It is not an admission or transfer decision. The question weights are project-defined heuristics.")
    st.subheader("Program comparison")
    core = {i: set(kb.categories(i)[0]["courses"]) for i in kb.programs}
    st.dataframe(pd.DataFrame([{"Program": p["name"], "Total credit hours": str(kb.requirements[i]["total_credits"] or "To be confirmed"),
                                "Core courses": len(core[i]),
                                "Core courses unique to this program": ", ".join(sorted(core[i] - set().union(*(core[o] for o in core if o != i))))}
                               for i, p in kb.programs.items()]), hide_index=True, width="stretch")
    st.caption("Official program descriptions have not been supplied.")
    st.subheader("Tell us about yourself")
    st.caption("1 = strongly disagree, 3 = neutral, 5 = strongly agree")
    with st.form("quiz"):
        answers = {q["id"]: st.slider(q["text"], 1, 5, 3) for q in kb.questions}
        go = st.form_submit_button("Get recommendation", type="primary")
    if go:
        st.session_state["advice"] = recommend(kb, answers)
    result = st.session_state.get("advice")
    if not result:
        return
    top = result["ranking"][0]
    if result["clear"]:
        st.success(f"Suggested program: **{top['name']}** (match score {top['score']})")
    else:
        st.warning("Your answers do not clearly favour one program. Compare them below and talk to an academic advisor.")
    df = pd.DataFrame(result["ranking"])
    fig = px.bar(df, x="score", y="name", orientation="h", range_x=[0, 100], labels={"score": "Match score (50 = neutral)", "name": ""}, color_discrete_sequence=["#1d4ed8"])
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, width="stretch")
    for r in result["ranking"]:
        with st.expander(f"{r['name']}: why this score", expanded=r is top):
            if r["description"]:
                st.write(r["description"])
            st.markdown("**Supporting criteria**\n" + ("\n".join(f"- {t}" for t in r["supporting"]) or "\n- None"))
            st.markdown("**Criteria against**\n" + ("\n".join(f"- {t}" for t in r["opposing"]) or "\n- None"))
