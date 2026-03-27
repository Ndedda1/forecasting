import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from statsmodels.tsa.holtwinters import ExponentialSmoothing

# --- PAGE SETUP ---
st.set_page_config(page_title="Clinic Analysis Pro", layout="wide")
st.title("🏥 Clinical Intelligence Dashboard")

# --- 1. DATA INGESTION ---
uploaded_file = st.sidebar.file_uploader("Upload Patient Data", type=['xlsx', 'csv'])

if uploaded_file:
    # (Assuming the cleaning logic we built earlier)
    df_raw = pd.read_excel(uploaded_file)
    visit_cols = [c for c in df_raw.columns if 'visits' in c]
    
    # Identify Top 10 for the default view
    df_raw['Total_Volume'] = df_raw[visit_cols].sum(axis=1)
    top_10_names = df_raw.sort_values('Total_Volume', ascending=False).head(10)['disease_name'].tolist()

    # --- 2. INTERACTIVE FILTERS ---
    st.sidebar.markdown("---")
    selected_diseases = st.sidebar.multiselect(
        "Select Diseases to Analyze", 
        options=df_raw['disease_name'].unique(),
        default=top_10_names[:3] # Default to top 3
    )

    # --- 3. MAIN DASHBOARD ---
    if selected_diseases:
        st.subheader("Historical Trends & Tomorrow's Forecast")
        
        # Create a container for the charts
        for disease in selected_diseases:
            with st.expander(f"Detailed Analysis: {disease}", expanded=True):
                # Prepare Data
                row = df_raw[df_raw['disease_name'] == disease]
                history = row[visit_cols].values.flatten().astype(float)
                
                # Run ETS Model
                model = ExponentialSmoothing(history, trend='add', seasonal=None).fit()
                forecast = max(0, round(model.forecast(1)[0]))
                
                # --- PLOTLY CHART ---
                fig = go.Figure()

                # Historical Line
                fig.add_trace(go.Scatter(
                    x=list(range(len(history))), 
                    y=history,
                    mode='lines+markers',
                    name='Actual Visits',
                    line=dict(color='#1f77b4', width=3)
                ))

                # Forecast Point
                fig.add_trace(go.Scatter(
                    x=[len(history)], 
                    y=[forecast],
                    mode='markers',
                    name='Tomorrow\'s Forecast',
                    marker=dict(color='red', size=12, symbol='star')
                ))

                fig.update_layout(
                    title=f"Trend for {disease}",
                    xaxis_title="Days in March",
                    yaxis_title="Patient Count",
                    hovermode="x unified",
                    height=300
                )
                
                st.plotly_chart(fig, use_container_width=True)
                st.write(f"**Predicted for Tomorrow:** {forecast} patients")

    else:
        st.warning("Please select at least one disease from the sidebar to view charts.")

else:
    st.info("👋 Welcome! Please upload your 'Patient Diagnosis.xlsx' file to begin the analysis.")