# sim/utils.py
import pandas as pd
import statistics
import plotly.express as px


def log_to_df(log):
    return pd.DataFrame(log).sort_values("arrival").reset_index(drop=True)


def compute_metrics(df, sim_time):
    n = len(df)
    avg_wait = df["wait"].mean() if n > 0 else 0
    avg_service = df["service"].mean() if n > 0 else 0
    avg_turnaround = (df["end"] - df["arrival"]).mean() if n > 0 else 0
    busy_time = df["service"].sum()
    utilization = busy_time / sim_time if sim_time else None
    return {
        "n_customers": n,
        "avg_wait": avg_wait,
        "avg_service": avg_service,
        "avg_turnaround": avg_turnaround,
        "total_busy": busy_time,
        "utilization": utilization,
    }


# def make_gantt(df):
#     if df.empty:
#         return None
#     plot_df = df[['id', 'start', 'end']].copy()
#     plot_df['duration'] = plot_df['end'] - plot_df['start']
#     fig = px.timeline(
#         plot_df,
#         x_start="start",
#         x_end="end",
#         y="id",
#         title="Passport Office Service Timeline"
#     )
#     fig.update_yaxes(autorange="reversed")
#     return fig

def make_gantt(df):
    """
    Create a Gantt chart (service timeline) from the simulation dataframe.
    """
    if df.empty:
        return None

    plot_df = df[["id", "start", "end"]].copy()
    plot_df["duration"] = plot_df["end"] - plot_df["start"]

    fig = px.timeline(
        plot_df,
        x_start="start",
        x_end="end",
        y="id",
        title="Passport Office Service Timeline",
    )
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(
        xaxis_title="Time (minutes)",
        yaxis_title="Customers",
        showlegend=False,
        height=600,
    )
    return fig
