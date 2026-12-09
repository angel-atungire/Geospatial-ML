# Streamlit app: Inadequate ANC hotspots in Uganda (Project 2 deployment)
import json
from pathlib import Path
import folium
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

HERE = Path(__file__).parent / "data"
TIER_COL = {"Priority": "#b2182b", "Watch": "#f4a582", "Lower": "#d1e5f0", "No survey data": "#f0f0f0"}

@st.cache_data
def load():
    gj = json.loads((HERE / "districts.geojson").read_text())
    df = pd.DataFrame([f["properties"] for f in gj["features"]])
    return gj, df, pd.read_csv(HERE / "regions.csv"), json.loads((HERE / "model_card.json").read_text())

gj, df, regions, card = load()
st.set_page_config(page_title="ANC hotspots, Uganda", layout="wide")
st.title("Where is inadequate antenatal care concentrated in Uganda?")
st.caption(f"{card['data']}. Outcome: {card['outcome']}. National prevalence {card['national_prevalence_%']}%.")

with st.sidebar:
    st.header("Filters")
    reg = st.multiselect("Region", sorted(df["region"].dropna().unique()))
    tiers = st.multiselect("Tier", ["Priority", "Watch", "Lower"], default=["Priority", "Watch", "Lower"])
    st.markdown("**Tiers**")
    for k, v in card["tiers"].items():
        st.markdown(f"- **{k}**: {v}")

sel = df[df["tier"].isin(tiers) & (df["region"].isin(reg) if reg else True)]
c1, c2, c3 = st.columns(3)
c1.metric("Priority districts", int((sel["tier"] == "Priority").sum()))
c2.metric("Watch districts", int((sel["tier"] == "Watch").sum()))
c3.metric("Model AUC (unseen areas)", card["deployed_model_auc"], f"{card['deployed_model_auc'] - card['socioeconomic_only_auc']:+.3f} from geography")

tab_map, tab_table, tab_regions, tab_card = st.tabs(["Map", "District table", "Regions", "Model card"])
with tab_map:
    m = folium.Map(location=[1.37, 32.3], zoom_start=7, tiles="OpenStreetMap")
    keep = set(sel["district"])
    def style(f):
        p = f["properties"]
        return {"fillColor": TIER_COL.get(p.get("tier"), "#f0f0f0"), "color": "#555", "weight": 0.5,
                "fillOpacity": 0.75 if p.get("district") in keep else 0.1}
    folium.GeoJson(gj, style_function=style,
                   tooltip=folium.GeoJsonTooltip(fields=["district", "region", "tier", "eb_%", "pred_%", "suggested_focus"],
                                                 aliases=["District", "Region", "Tier", "Observed, smoothed (%)", "Predicted (%)", "Suggested focus"])).add_to(m)
    if hasattr(st, "iframe"):                      # newer Streamlit versions
        st.iframe(m.get_root().render(), height=620)
    else:
        components.html(m._repr_html_(), height=620)
with tab_table:
    cols = ["district", "region", "tier", "weighted_%", "eb_%", "pred_%", "clusters", "women", "modifiable_drivers", "suggested_focus"]
    out = sel[cols].sort_values(["tier", "eb_%"], key=lambda s: s.map({"Priority": 0, "Watch": 1, "Lower": 2}) if s.name == "tier" else -s)
    st.dataframe(out, hide_index=True)
    st.download_button("Download as CSV", out.to_csv(index=False), "anc_priority_districts.csv", "text/csv")
    d = st.selectbox("District details", out["district"])
    if d:
        r = out.set_index("district").loc[d]
        st.markdown(f"**{d}** ({r['region']}): tier **{r['tier']}**; observed {r['weighted_%']}% "
                    f"(smoothed {r['eb_%']}%), predicted {r['pred_%']}%, from {int(r['clusters'])} survey clusters.")
        st.markdown(f"Modifiable drivers: {r['modifiable_drivers']}. Suggested focus: {r['suggested_focus']}.")
with tab_regions:
    st.dataframe(regions, hide_index=True)
with tab_card:
    st.json(card)
