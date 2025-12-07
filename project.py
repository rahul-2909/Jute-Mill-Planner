import streamlit as st
import pandas as pd
import math

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Jute Mill Planner", layout="wide")

# --- TITLE ---
st.title("🏭 Computerized Jute Mill Planning System")
st.markdown("Enter your daily production target and view the required machinery and raw material plan.")

# Function to load and prepare machine data
@st.cache_data
def load_data():
    try:
        # Load the CSV file
        df = pd.read_csv("machine_data.csv")
        # Ensure the calculation order is correct (backward from Spinning)
        df = df.sort_values(by="Stage", ascending=False)
        return df
    except FileNotFoundError:
        st.error("ERROR: 'machine_data.csv' not found. Please ensure the file is in the same directory as app.py.")
        return pd.DataFrame()

machine_df = load_data()

# Check if data loaded successfully
if not machine_df.empty:

    # --- SIDEBAR: INPUT TARGET ---
    st.sidebar.header("1. Production Target")
    target_production = st.sidebar.number_input(
        "Target Yarn Production (kg/day)", 
        min_value=100.0, 
        value=5000.0, 
        step=100.0
    )

    st.sidebar.header("2. Machine Parameters (For Reference)")
    st.sidebar.dataframe(machine_df[['Machine_Name', 'Capacity_kg_per_day', 'Efficiency']])

    # --- MAIN CALCULATION LOGIC ---
    
    current_requirement = target_production
    results_list = []

    # Iterate through the DataFrame (which is sorted 6 down to 1)
    for index, row in machine_df.iterrows():
        machine_name = row['Machine_Name']
        capacity = row['Capacity_kg_per_day']
        efficiency = row['Efficiency']
        waste = row['Waste_Percent']
        
        # 1. Calculate Machine Output (Adjusted Capacity)
        adjusted_output = capacity * efficiency
        
        # 2. Calculate Machines Needed
        machines_count = math.ceil(current_requirement / adjusted_output)
        
        # 3. Store Results
        results_list.append({
            "Stage": row['Stage'],
            "Process": machine_name,
            "Input Required (kg)": round(current_requirement, 2),
            "Adjusted Machine Output (kg/day)": round(adjusted_output, 2),
            "Machines Required (Units)": machines_count
        })
        
        # 4. Calculate Requirement for the NEXT STAGE (Working Backward)
        # Input Required = Output Desired / (1 - waste_percent)
        current_requirement = current_requirement / (1 - waste)

    # --- DISPLAY RESULTS ---
    results_df = pd.DataFrame(results_list)
    st.subheader(f"✅ Calculated Plan for {target_production:,.0f} kg Yarn")

    # Show the core planning table
    st.table(results_df.set_index("Stage"))
    
    st.markdown("---")
    
    # Show Summary Metrics
    total_raw_jute = current_requirement
    st.success(f"🌿 **Total Raw Jute Required (to be batched):** **{total_raw_jute:,.2f} kg**")

    st.info("💡 Calculation Notes: Waste percentages are automatically added back to determine the input requirement for the preceding machine.")