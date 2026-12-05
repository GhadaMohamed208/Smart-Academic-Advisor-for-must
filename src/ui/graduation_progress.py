import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from . import common
from ..modules.graduation_tracker import progress

def render(kb):
    st.title("Graduation Progress")
    s = common.student(kb)
    g = progress(kb, s)
    known = g["total"] is not None
    cols = st.columns(4)
    values = [("Required credits", g["total"] if known else "To be confirmed"), ("Counted credits", g["counted"]),
              ("Remaining", g["remaining"] if known else "To be confirmed"),
              ("Completion", f"{g['percent']}%") if known else ("Chart items done", f"{g['items_done']} / {g['items_total']}")]
    for col, (k, v) in zip(cols, values):
        common.card(col, k, v)
    left, right = st.columns([1, 2])
    done, rest = (g["counted"], g["remaining"]) if known else (g["items_done"], g["items_total"] - g["items_done"])
    pie = go.Figure(go.Pie(labels=["Completed", "Remaining"], values=[done, rest], hole=.65, marker_colors=["#1d4ed8", "#dbe3f3"], sort=False))
    pie.update_layout(height=320, margin=dict(t=30, b=10), title_text="Credit hours" if known else "Chart requirements (count)")
    left.plotly_chart(pie, width="stretch")
    names = [c["id"] for c in g["categories"]]
    bar = go.Figure([go.Bar(name="Completed", x=names, y=[c["items_done"] for c in g["categories"]], marker_color="#1d4ed8"),
                     go.Bar(name="Outstanding", x=names, y=[c["items_required"] - c["items_done"] for c in g["categories"]], marker_color="#cbd5e1")])
    bar.update_layout(barmode="stack", height=320, margin=dict(t=30, b=10), yaxis_title="Number of courses / items")
    right.plotly_chart(bar, width="stretch")
    if g["blockers"]:
        st.warning("Outstanding:\n\n- " + "\n- ".join(g["blockers"]))
    else:
        st.success("All requirements shown in the chart are complete.")
    if g["to_confirm"]:
        st.info("Graduation readiness cannot be declared until the faculty confirms:\n\n- " + "\n- ".join(g["to_confirm"]))
    elif g["ready"]:
        st.success("All recorded graduation requirements are met. Confirm officially with the faculty.")
    st.dataframe(pd.DataFrame([{"Category": c["name"], "Required items": c["items_required"], "Done": c["items_done"], "Credits counted": c["counted"],
                                "Extra credits (not counted)": c["surplus"]} for c in g["categories"]]), hide_index=True, width="stretch")
    for c in g["categories"]:
        with st.expander(c["name"]):
            st.markdown("**Completed:** " + (", ".join(c["completed"]) or "none"))
            label = "Options" if c["type"] == "elective" else "Remaining"
            st.markdown(f"**{label}:** " + (", ".join(c["remaining"]) or "none"))
