import io
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

st.set_page_config(
    page_title="EcoTrack | Eco-Footprint & Electricity Estimator",
    page_icon="🌱",
    layout="wide",
)

DB_PATH = Path(__file__).with_name("ecotrack_history.db")
ELECTRICITY_CO2_KG_PER_KWH = 0.82  # Approximate grid factor; edit for your region.
PETROL_CO2_KG_PER_LITRE = 2.31
DAYS_PER_MONTH = 30

# ---------- Storage ----------
def initialise_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                visitor_name TEXT NOT NULL,
                electricity_kwh REAL NOT NULL,
                electricity_bill REAL NOT NULL,
                fuel_litres REAL NOT NULL,
                total_co2 REAL NOT NULL
            )
        """)

def save_entry(name, electricity_kwh, bill, fuel_litres, total_co2):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """INSERT INTO entries
               (created_at, visitor_name, electricity_kwh, electricity_bill,
                fuel_litres, total_co2)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (datetime.now().isoformat(timespec="seconds"), name,
             electricity_kwh, bill, fuel_litres, total_co2),
        )

def load_entries():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            """SELECT created_at, visitor_name, electricity_kwh,
                      electricity_bill, fuel_litres, total_co2
               FROM entries ORDER BY id DESC LIMIT 100""", conn
        )

initialise_database()

# ---------- Session state ----------
if "visitor_name" not in st.session_state:
    st.session_state.visitor_name = "Visitor"
if "saved_this_session" not in st.session_state:
    st.session_state.saved_this_session = False

# ---------- Header ----------
st.title("🌱 EcoTrack")
st.subheader("Eco-Footprint & Electricity Bill Estimator")
st.write(
    "Estimate household electricity use, monthly cost, transport fuel use "
    "and an approximate carbon footprint. Use the camera section to capture "
    "a photo of an appliance or meter for your project record."
)
st.caption("Educational estimate only. Actual bills and emissions vary by location and provider.")

with st.sidebar:
    st.header("⚙️ Project settings")
    visitor_name = st.text_input("Visitor / team name", value=st.session_state.visitor_name)
    st.session_state.visitor_name = visitor_name.strip() or "Visitor"
    tariff = st.number_input("Electricity rate (₹ per kWh)", min_value=0.0, value=7.5, step=0.5)
    monthly_budget = st.number_input("Monthly electricity budget (₹)", min_value=0.0, value=2000.0, step=100.0)
    grid_factor = st.number_input(
        "Electricity CO₂ factor (kg per kWh)",
        min_value=0.0, value=ELECTRICITY_CO2_KG_PER_KWH, step=0.01,
        help="Approximate default. Change this if your teacher provides a local factor."
    )
    st.caption("Default factors are illustrative estimates, not official billing values.")

# ---------- Electricity calculator ----------
st.header("1. ⚡ Household Electricity Calculator")
st.write("Edit appliance quantities, power ratings and average daily usage.")

default_appliances = pd.DataFrame([
    {"Appliance": "Fan", "Quantity": 3, "Power (W)": 75, "Hours/day": 8},
    {"Appliance": "LED light", "Quantity": 5, "Power (W)": 9, "Hours/day": 6},
    {"Appliance": "Air conditioner", "Quantity": 1, "Power (W)": 1500, "Hours/day": 5},
    {"Appliance": "Refrigerator", "Quantity": 1, "Power (W)": 180, "Hours/day": 10},
    {"Appliance": "Television", "Quantity": 1, "Power (W)": 100, "Hours/day": 4},
    {"Appliance": "Computer / laptop", "Quantity": 1, "Power (W)": 90, "Hours/day": 5},
])
edited_appliances = st.data_editor(
    default_appliances,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "Quantity": st.column_config.NumberColumn(min_value=0, step=1),
        "Power (W)": st.column_config.NumberColumn(min_value=0, step=5),
        "Hours/day": st.column_config.NumberColumn(min_value=0.0, max_value=24.0, step=0.5),
    },
    key="appliance_editor",
)

appliances = edited_appliances.copy()
for col in ["Quantity", "Power (W)", "Hours/day"]:
    appliances[col] = pd.to_numeric(appliances[col], errors="coerce").fillna(0)
appliances["Daily kWh"] = (
    appliances["Quantity"] * appliances["Power (W)"] * appliances["Hours/day"] / 1000
)
appliances["Monthly kWh"] = appliances["Daily kWh"] * DAYS_PER_MONTH
electricity_kwh = float(appliances["Monthly kWh"].sum())
electricity_bill = electricity_kwh * tariff
electricity_co2 = electricity_kwh * grid_factor

c1, c2, c3 = st.columns(3)
c1.metric("Monthly electricity", f"{electricity_kwh:,.1f} kWh")
c2.metric("Estimated electricity bill", f"₹{electricity_bill:,.0f}")
c3.metric("Electricity CO₂", f"{electricity_co2:,.1f} kg")

if electricity_bill > monthly_budget:
    st.warning(f"Your estimate is ₹{electricity_bill - monthly_budget:,.0f} above the monthly budget.")
else:
    st.success(f"Your estimate is ₹{monthly_budget - electricity_bill:,.0f} within the monthly budget.")

with st.expander("See appliance-wise usage"):
    st.dataframe(appliances, use_container_width=True, hide_index=True)
    chart_data = appliances[["Appliance", "Monthly kWh"]].set_index("Appliance")
    st.bar_chart(chart_data)

# ---------- Transport calculator ----------
st.header("2. 🛵 Transport Fuel & CO₂ Calculator")
t1, t2 = st.columns(2)
with t1:
    distance_km = st.number_input("Distance travelled per day (km)", min_value=0.0, value=20.0, step=1.0)
with t2:
    mileage = st.number_input("Vehicle mileage (km per litre)", min_value=0.1, value=45.0, step=1.0)

monthly_distance = distance_km * DAYS_PER_MONTH
fuel_litres = monthly_distance / mileage if mileage > 0 else 0.0
fuel_co2 = fuel_litres * PETROL_CO2_KG_PER_LITRE
total_co2 = electricity_co2 + fuel_co2

m1, m2, m3 = st.columns(3)
m1.metric("Monthly distance", f"{monthly_distance:,.0f} km")
m2.metric("Estimated petrol", f"{fuel_litres:,.1f} L")
m3.metric("Transport CO₂", f"{fuel_co2:,.1f} kg")

st.header("3. 🌍 Your Estimated Monthly Footprint")
st.metric("Combined electricity + petrol emissions", f"{total_co2:,.1f} kg CO₂")
emissions_chart = pd.DataFrame({
    "Source": ["Electricity", "Petrol"],
    "CO₂ (kg)": [electricity_co2, fuel_co2],
}).set_index("Source")
st.bar_chart(emissions_chart)

# ---------- Tips and achievement ----------
st.header("4. 💡 Personalised Saving Tips")
tips = []
if electricity_kwh > 300:
    tips.append("Review high-use appliances such as air conditioners and refrigerators.")
if any((appliances["Appliance"].str.contains("Air conditioner", case=False, na=False)) &
       (appliances["Hours/day"] > 4)):
    tips.append("Try a moderate AC setting and switch it off when the room is empty.")
if fuel_litres > 30:
    tips.append("Combine nearby trips, walk or cycle for short journeys when safe, and consider public transport.")
if not tips:
    tips.append("Keep monitoring usage, switch off unused appliances and prefer efficient LED lighting.")
tips.extend([
    "Unplug chargers and devices when they are not in use.",
    "Use daylight and ventilation when practical.",
    "Compare your actual electricity bill with this estimate each month."
])
for tip in tips:
    st.write(f"• {tip}")

if total_co2 < 100:
    level = "Eco Starter"
elif total_co2 < 250:
    level = "Green Learner"
elif total_co2 < 500:
    level = "Eco Champion"
else:
    level = "Footprint Explorer"
st.info(f"🏅 EcoTrack level: **{level}** — use the estimates to identify possible savings.")

# ---------- Camera ----------
st.header("5. 📸 Camera: Capture an Appliance or Meter")
st.write(
    "Allow camera access in your browser, then take a photo of an appliance "
    "or electricity meter. The photo is not analysed automatically."
)
camera_photo = st.camera_input("Open camera and take a photo")
if camera_photo is not None:
    try:
        captured_image = Image.open(camera_photo)
        st.success("Photo captured.")
        st.image(captured_image, caption="EcoTrack project photo", use_container_width=True)
        st.download_button(
            "⬇️ Download captured photo",
            data=camera_photo.getvalue(),
            file_name="ecotrack_photo.jpg",
            mime="image/jpeg",
        )
    except Exception as exc:
        st.error(f"Could not display this photo: {exc}")

# ---------- Export and save ----------
st.header("6. 📁 Save / Export Your Report")
report = pd.DataFrame([{
    "Visitor": st.session_state.visitor_name,
    "Monthly electricity (kWh)": round(electricity_kwh, 2),
    "Estimated electricity bill (INR)": round(electricity_bill, 2),
    "Monthly distance (km)": round(monthly_distance, 2),
    "Petrol (litres)": round(fuel_litres, 2),
    "Electricity CO2 (kg)": round(electricity_co2, 2),
    "Transport CO2 (kg)": round(fuel_co2, 2),
    "Total CO2 (kg)": round(total_co2, 2),
    "EcoTrack level": level,
}])
csv_data = report.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download your EcoTrack report (CSV)",
    data=csv_data,
    file_name="ecotrack_report.csv",
    mime="text/csv",
)

consent = st.checkbox("I agree to save this summary in the local project history.")
if st.button("💾 Save summary to project history", disabled=not consent):
    save_entry(st.session_state.visitor_name, electricity_kwh, electricity_bill, fuel_litres, total_co2)
    st.success("Summary saved to this app's local SQLite history.")

with st.expander("View recent saved project entries"):
    history = load_entries()
    if history.empty:
        st.write("No saved entries yet.")
    else:
        st.dataframe(history, use_container_width=True, hide_index=True)
        st.download_button(
            "Download history (CSV)",
            data=history.to_csv(index=False).encode("utf-8"),
            file_name="ecotrack_history.csv",
            mime="text/csv",
        )

if st.button("🔄 Start a new visitor session"):
    st.session_state.visitor_name = "Visitor"
    st.session_state.saved_this_session = False
    st.rerun()

st.divider()
st.caption(
    "EcoTrack is a student demonstration model. Electricity use is calculated as "
    "quantity × watts × hours ÷ 1000 × 30 days. The CO₂ factors are approximate "
    "and should be replaced with locally approved values if required."
)
