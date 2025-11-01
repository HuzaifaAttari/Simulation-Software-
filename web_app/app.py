import sys, os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# web_app/app.py
import streamlit as st
import pandas as pd
import simpy
from sim.engine import PassportSim
from sim.utils import log_to_df, compute_metrics, make_gantt  # adjust imports


st.set_page_config(layout="wide", page_title="Passport Office Simulator")

st.title("Passport Office Queue Simulator")

with st.sidebar:
    st.header("Simulation inputs")
    mode = st.selectbox("Input mode", ["Synthetic (rates)", "Upload CSV"])
    servers = st.number_input("Servers (counters)", min_value=1, value=3)
    sim_time = st.number_input("Simulation time (minutes)", min_value=10, value=480)
    seed = st.number_input("Random seed (0 means random)", value=42)
    run_btn = st.button("Run simulation")

if mode == "Synthetic (rates)":
    arrival_rate = st.number_input(
        "Arrival rate λ (per minute)", min_value=0.01, value=0.2
    )
    service_rate = st.number_input(
        "Service rate μ (per minute)", min_value=0.01, value=0.25
    )
    # convert minutes to same time unit — ensure consistency
else:
    uploaded = st.file_uploader(
        "Upload CSV with 'arrival' or 'interarrival' and 'service' columns",
        type=["csv"],
    )

if run_btn:
    env = simpy.Environment()
    if seed == 0:
        s = None
    else:
        s = int(seed)
    sim = PassportSim(
        env,
        servers=int(servers),
        arrival_rate=float(arrival_rate) if mode == "Synthetic (rates)" else None,
        service_rate=float(service_rate) if mode == "Synthetic (rates)" else None,
        sim_time=float(sim_time),
        seed=s,
    )
    # If user uploaded CSV, you'd create arrival_generator and service_generator from it (not shown)
    log = sim.run()
    df = log_to_df(log)
    metrics = compute_metrics(df, sim_time)
    # Show KPIs
    st.metric("Customers served", metrics["n_customers"])
    st.metric("Avg waiting time", f"{metrics['avg_wait']:.2f} min")
    st.metric("Utilization", f"{metrics['utilization']:.2%}")
    # Gantt
    import plotly.express as px

    fig = px.timeline(df, x_start="start", x_end="end", y="id")
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, use_container_width=True)
    # Table and CSV export
    st.dataframe(df)
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", csv, file_name="sim_log.csv", mime="text/csv")
