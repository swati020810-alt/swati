import io
from datetime import datetime

import pandas as pd
import streamlit as st
import altair as alt
from PIL import Image

# ------------------------------------------------------------
# EcoTrack | Premium Green Edition
# A school-friendly estimate tool. Values are editable examples.
# ------------------------------------------------------------

st.set_page_config(
    page_title="EcoTrack | Sustainable Living Dashboard",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Theme ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --forest:#174B3A; --leaf:#2F7658; --mint:#E7F2E9; --cream:#F7F7F0; --ink:#20332B; }
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: linear-gradient(135deg,#F7F8F2 0%,#EEF5EE 55%,#F8F7F0 100%); color:var(--ink); }
h1,h2,h3 { font-family:'Manrope',sans-serif; color:#174B3A; }
.hero { background:linear-gradient(120deg,#123F32,#2F7658); padding:30px 34px; border-radius:22px; color:white; margin:4px 0 22px 0; box-shadow:0 12px 30px rgba(23,75,58,.13); }
.hero h1 { color:white; font-size:2.35rem; margin:0 0 6px 0; }
.hero p { color:#E5F1E7; margin:0; font-size:1.02rem; }
.eyebrow { text-transform:uppercase; letter-spacing:2px; font-size:.72rem; font-weight:700; color:#C8E5D0; }
.metric-card { background:rgba(255,255,255,.92); border:1px solid #DFE9DF; border-radius:17px; padding:18px 20px; box-shadow:0 5px 18px rgba(24,63,46,.05); min-height:118px; }
.metric-label { color:#668071; font-size:.82rem; font-weight:700; text-transform:uppercase; letter-spacing:.7px; }
.metric-value { color:#174B3A; font-family:'Manrope',sans-serif; font-size:1.8rem; font-weight:800; margin-top:7px; }
.metric-note { color:#718176; font-size:.78rem; margin-top:3px; }
.panel { background:white; border:1px solid #E0E9E0; border-radius:18px; padding:20px 22px; }
.tip { background:#EAF4EB; border-left:5px solid #3B8A60; border-radius:12px; padding:14px 16px; margin:8px 0; }
.small-muted { color:#718176; font-size:.86rem; }
div[data-testid="stMetric"] { background:white; padding:15px 18px; border:1px solid #DFE9DF; border-radius:16px; }
.stButton>button, .stDownloadButton>button { border-radius:12px; font-weight:700; }
section[data-testid="stSidebar"] { background:#EEF4EC; }
</style>
""", unsafe_allow_html=True)

# ---------- Constants ----------
DEFAULT_APPLIANCES = [
    {"Appliance": "Ceiling fan", "Quantity": 2, "Power (W)": 75, "Hours/day": 8},
    {"Appliance": "LED bulb", "Quantity": 4, "Power (W)": 9, "Hours/day": 5},
    {"Appliance": "Air conditioner", "Quantity": 1, "Power (W)": 1500, "Hours/day": 4},
    {"Appliance": "Refrigerator", "Quantity": 1, "Power (W)": 180, "Hours/day": 8},
    {"Appliance": "Television", "Quantity": 1, "Power (W)": 100, "Hours/day": 3},
    {"Appliance": "Laptop", "Quantity": 1, "Power (W)": 60, "Hours/day": 5},
]
GRID_KG_PER_KWH = 0.82  # illustrative grid-emissions factor; editable below
PETROL_KG_PER_LITRE = 2.31  # approximate direct-use factor

# ---------- Header ----------
st.markdown("""
<div class="hero">
  <div class="eyebrow">Small changes • Greener tomorrow</div>
  <h1>🌿 EcoTrack</h1>
  <p>Your personal sustainability dashboard — understand energy use, estimate emissions, and discover practical ways to save.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🌱 EcoTrack")
    st.caption("Premium Green Edition")
    st.markdown("---")
    page = st.radio("Explore dashboard", ["Overview", "Energy calculator", "Travel footprint", "Camera & report", "About the estimates"])
    st.markdown("---")
    st.caption("Designed as an educational estimator. Results are approximate.")

# ---------- Helpers ----------
def metric_card(label, value, note):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True,
    )

def kg_text(value):
    return f"{value:,.1f} kg"

def appliance_dataframe():
    if "appliances" not in st.session_state:
        st.session_state.appliances = pd.DataFrame(DEFAULT_APPLIANCES)
    return st.session_state.appliances.copy()

if "monthly_history" not in st.session_state:
    st.session_state.monthly_history = []

# ---------- Energy calculations ----------
if page in ["Overview", "Energy calculator", "Camera & report", "About the estimates"]:
    if page == "Energy calculator":
        st.subheader("⚡ Home energy calculator")
        st.write("Add the appliances you use at home. You can edit every example value.")
        edited = st.data_editor(
            appliance_dataframe(),
            num_rows="dynamic",
            use_container_width=True,
            key="appliance_editor",
            column_config={
                "Appliance": st.column_config.TextColumn("Appliance"),
                "Quantity": st.column_config.NumberColumn("Quantity", min_value=0, step=1),
                "Power (W)": st.column_config.NumberColumn("Power (watts)", min_value=0, step=5),
                "Hours/day": st.column_config.NumberColumn("Hours per day", min_value=0.0, max_value=24.0, step=0.5),
            },
        )
        st.session_state.appliances = edited.copy()
    else:
        edited = appliance_dataframe()

    safe = edited.copy()
    for col in ["Quantity", "Power (W)", "Hours/day"]:
        safe[col] = pd.to_numeric(safe[col], errors="coerce").fillna(0).clip(lower=0)
    safe["Hours/day"] = safe["Hours/day"].clip(upper=24)
    safe["Daily kWh"] = safe["Quantity"] * safe["Power (W)"] * safe["Hours/day"] / 1000
    safe["Monthly kWh"] = safe["Daily kWh"] * 30
    total_kwh = float(safe["Monthly kWh"].sum())
    rate = st.sidebar.number_input("Electricity rate (₹ per unit)", min_value=0.0, value=7.0, step=0.5)
    fixed_charge = st.sidebar.number_input("Other monthly charges (₹)", min_value=0.0, value=100.0, step=10.0)
    bill = total_kwh * rate + fixed_charge
    grid_factor = st.sidebar.number_input("Grid emissions factor (kg CO₂/kWh)", min_value=0.0, value=GRID_KG_PER_KWH, step=0.01, help="Illustrative default. Change this if your teacher provides a local value.")
    electricity_co2 = total_kwh * grid_factor

    if page == "Overview":
        st.subheader("Your sustainability snapshot")
        st.write("A quick estimate based on the appliance examples. Visit **Energy calculator** to edit your household details.")
        c1,c2,c3,c4 = st.columns(4)
        with c1: metric_card("Monthly energy", f"{total_kwh:,.1f} kWh", "Estimated electricity use")
        with c2: metric_card("Estimated bill", f"₹{bill:,.0f}", "Energy charge + other charges")
        with c3: metric_card("Electricity CO₂", kg_text(electricity_co2), "Estimated per month")
        with c4: metric_card("Appliances", f"{len(safe)}", "Rows in your energy list")
        st.markdown("### Energy use by appliance")
        chart_data = safe[safe["Monthly kWh"] > 0].sort_values("Monthly kWh", ascending=False)
        if not chart_data.empty:
            chart = alt.Chart(chart_data).mark_bar(cornerRadiusEnd=7, color="#39835D").encode(
                x=alt.X("Monthly kWh:Q", title="Monthly electricity (kWh)"),
                y=alt.Y("Appliance:N", sort="-x", title=None),
                tooltip=["Appliance", "Quantity", "Power (W)", "Hours/day", alt.Tooltip("Monthly kWh:Q", format=".1f")],
            ).properties(height=260)
            st.altair_chart(chart, use_container_width=True)
        else:
            st.info("Add appliance values in Energy calculator to see the chart.")
        st.markdown("### Three simple ways to save")
        for tip in [
            "Switch off lights, fans, and chargers when they are not needed.",
            "Use daylight when possible and choose LED lighting.",
            "Set air-conditioning to a comfortable moderate temperature and keep doors closed.",
        ]:
            st.markdown(f'<div class="tip">💡 {tip}</div>', unsafe_allow_html=True)

    elif page == "Energy calculator":
        c1,c2,c3 = st.columns(3)
        with c1: st.metric("Monthly energy", f"{total_kwh:,.2f} kWh")
        with c2: st.metric("Estimated monthly bill", f"₹{bill:,.2f}")
        with c3: st.metric("Electricity emissions", kg_text(electricity_co2))
        st.markdown("### Detailed appliance breakdown")
        st.dataframe(safe[["Appliance","Quantity","Power (W)","Hours/day","Daily kWh","Monthly kWh"]].style.format({
            "Daily kWh":"{:.2f}", "Monthly kWh":"{:.2f}", "Power (W)":"{:.0f}", "Hours/day":"{:.1f}"
        }), use_container_width=True, hide_index=True)
        st.caption("Formula: units (kWh) = quantity × power (W) × hours ÷ 1,000 × number of days.")
        st.markdown("### Compare your monthly budget")
        budget = st.number_input("Your electricity budget (₹)", min_value=0.0, value=1500.0, step=100.0)
        if budget > 0:
            difference = budget - bill
            if difference >= 0:
                st.success(f"Your estimate is ₹{difference:,.0f} below the budget.")
            else:
                st.warning(f"Your estimate is ₹{abs(difference):,.0f} above the budget.")
        st.markdown("### Estimated bill composition")
        st.write(f"Energy charge: ₹{total_kwh * rate:,.2f}  ·  Other charges: ₹{fixed_charge:,.2f}")

# ---------- Travel ----------
if page == "Travel footprint":
    st.subheader("🚲 Travel footprint estimator")
    st.write("Estimate fuel use for a petrol two-wheeler. This is a simplified educational calculation.")
    col1,col2 = st.columns(2)
    with col1:
        distance = st.number_input("Distance travelled per day (km)", min_value=0.0, value=10.0, step=1.0)
        mileage = st.number_input("Vehicle mileage (km per litre)", min_value=0.1, value=45.0, step=1.0)
    with col2:
        days = st.number_input("Travel days per month", min_value=0, max_value=31, value=22, step=1)
        petrol_factor = st.number_input("Petrol factor (kg CO₂ per litre)", min_value=0.0, value=PETROL_KG_PER_LITRE, step=0.01)
    litres = (distance * days / mileage) if mileage else 0
    fuel_co2 = litres * petrol_factor
    a,b,c = st.columns(3)
    with a: metric_card("Monthly distance", f"{distance*days:,.0f} km", "Estimated travel")
    with b: metric_card("Petrol used", f"{litres:,.2f} L", "Estimated fuel")
    with c: metric_card("Travel CO₂", kg_text(fuel_co2), "Approximate monthly emissions")
    st.markdown("### Lower-impact travel ideas")
    for tip in [
        "Walk or cycle for short, safe journeys.",
        "Share a ride with family when practical.",
        "Combine errands into one trip to reduce repeated travel.",
        "Use public transport where it is available and suitable.",
    ]:
        st.markdown(f'<div class="tip">🌍 {tip}</div>', unsafe_allow_html=True)

# ---------- Camera and report ----------
if page == "Camera & report":
    st.subheader("📸 Camera corner")
    st.write("Take a photo of an energy-saving habit, such as switching off unused lights or using daylight.")
    photo = st.camera_input("Take a project photo")
    if photo is not None:
        try:
            image = Image.open(photo)
            st.image(image, caption="Your EcoTrack project photo", use_container_width=True)
            st.download_button("⬇️ Download photo", data=photo.getvalue(), file_name="ecotrack_photo.jpg", mime=photo.type or "image/jpeg")
        except Exception:
            st.error("The photo could not be opened. Please try again.")

    st.markdown("### Download your report")
    # Recalculate from the current saved appliance table.
    df = appliance_dataframe()
    for col in ["Quantity", "Power (W)", "Hours/day"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).clip(lower=0)
    df["Hours/day"] = df["Hours/day"].clip(upper=24)
    df["Monthly kWh"] = df["Quantity"] * df["Power (W)"] * df["Hours/day"] * 30 / 1000
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download appliance report (CSV)", data=csv_bytes, file_name="ecotrack_energy_report.csv", mime="text/csv")
    st.info("Camera access depends on your browser permission. Streamlit Cloud uses HTTPS, which supports camera access in modern browsers.")

# ---------- Assumptions ----------
if page == "About the estimates":
    st.subheader("📘 How EcoTrack calculates estimates")
    st.markdown("""
    **Electricity consumption**

    `Monthly kWh = Quantity × Power (W) × Hours per day × 30 ÷ 1,000`

    **Estimated electricity bill**

    `Bill = Monthly kWh × Electricity rate + Other charges`

    **Electricity-related emissions**

    `Electricity CO₂ = Monthly kWh × Grid emissions factor`

    **Petrol use**

    `Monthly litres = Daily distance × Travel days ÷ Mileage`

    **Petrol-related emissions**

    `Travel CO₂ = Monthly litres × Petrol emissions factor`
    """)
    st.warning("These are estimates, not an official electricity bill or a precise personal carbon audit. Actual appliance consumption varies with usage, efficiency, weather, and local electricity supply.")
    st.markdown("### Default factors used")
    st.write(f"- Electricity: {GRID_KG_PER_KWH} kg CO₂ per kWh (illustrative default; editable in sidebar).")
    st.write(f"- Petrol: {PETROL_KG_PER_LITRE} kg CO₂ per litre (approximate direct-use estimate; editable on Travel footprint page).")
    st.markdown("### Project privacy")
    st.write("This version calculates in your browser session and does not require visitors to enter names, phone numbers, or addresses. Reports are downloaded by the visitor.")

st.markdown("---")
st.markdown('<p class="small-muted" style="text-align:center">🌿 EcoTrack · Learn your impact. Choose one change. Keep improving.</p>', unsafe_allow_html=True)
