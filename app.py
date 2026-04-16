import sys
import os
import streamlit as st
import plotly.graph_objects as go
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.collector import get_all_metrics, get_disk_metrics, get_process_metrics
from modules.database import (
    init_db,
    query_cpu_history,
    query_memory_history,
    query_network_history,
)
from modules.scheduler import MetricsScheduler

st.set_page_config(
    page_title="运维监控平台",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()


def format_bytes(size):
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PB"


def render_sidebar():
    with st.sidebar:
        st.title("运维监控平台")
        st.caption("Ops Monitor Dashboard")

        st.divider()
        st.subheader("设置")
        interval = st.slider("采集间隔 (秒)", 1, 60, 5)
        history_hours = st.selectbox(
            "历史数据范围", [1, 6, 12, 24], index=1, format_func=lambda x: f"{x} 小时"
        )
        refresh_seconds = st.slider("自动刷新间隔 (秒)", 5, 60, 10)

    return interval, history_hours, refresh_seconds


def render_overview(metrics):
    cpu = metrics["cpu"]
    mem = metrics["memory"]
    net = metrics["network"]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("CPU 使用率", f"{cpu['cpu_percent']}%", delta=f"{cpu['load_avg_1']}")
    with col2:
        st.metric(
            "内存使用率",
            f"{mem['memory_percent']}%",
            delta=f"{format_bytes(mem['memory_used'])}/{format_bytes(mem['memory_total'])}",
        )
    with col3:
        st.metric("网络发送", format_bytes(net["bytes_sent"]))
    with col4:
        st.metric("网络接收", format_bytes(net["bytes_recv"]))

    st.divider()


def render_cpu_chart(history):
    if not history:
        st.warning("暂无 CPU 历史数据，请稍后刷新")
        return

    df = pd.DataFrame(history)
    df = df.sort_values("timestamp")

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["cpu_percent"],
            mode="lines",
            name="CPU %",
            line=dict(color="#00d4ff", width=2),
            fill="tozeroy",
            fillcolor="rgba(0, 212, 255, 0.1)",
        )
    )
    if df["load_avg_1"].notna().any():
        fig.add_trace(
            go.Scatter(
                x=df["timestamp"],
                y=df["load_avg_1"],
                mode="lines",
                name="Load Avg (1m)",
                line=dict(color="#ff6b6b", width=1, dash="dash"),
            )
        )

    fig.update_layout(
        title="CPU 使用率趋势",
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        yaxis=dict(range=[0, 100], title="使用率 (%)"),
        xaxis=dict(showgrid=False),
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_memory_chart(history):
    if not history:
        st.warning("暂无内存历史数据，请稍后刷新")
        return

    df = pd.DataFrame(history)
    df = df.sort_values("timestamp")

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["memory_percent"],
            mode="lines",
            name="内存 %",
            line=dict(color="#7c5cfc", width=2),
            fill="tozeroy",
            fillcolor="rgba(124, 92, 252, 0.1)",
        )
    )
    if df["swap_percent"].notna().any():
        fig.add_trace(
            go.Scatter(
                x=df["timestamp"],
                y=df["swap_percent"],
                mode="lines",
                name="Swap %",
                line=dict(color="#ffa502", width=1, dash="dash"),
            )
        )

    fig.update_layout(
        title="内存使用率趋势",
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        yaxis=dict(range=[0, 100], title="使用率 (%)"),
        xaxis=dict(showgrid=False),
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_disk_table():
    disks = get_disk_metrics()
    if not disks:
        st.info("未检测到磁盘信息")
        return

    st.subheader("磁盘使用情况")
    data = []
    for d in disks:
        data.append(
            {
                "设备": d["device"],
                "挂载点": d["mountpoint"],
                "文件系统": d["fstype"],
                "总容量": format_bytes(d["total"]),
                "已使用": format_bytes(d["used"]),
                "可用": format_bytes(d["free"]),
                "使用率": f"{d['percent']}%",
            }
        )
    st.dataframe(pd.DataFrame(data), use_container_width=True)


def render_process_table():
    processes = get_process_metrics(top_n=10)
    if not processes:
        return

    st.subheader("Top 10 进程（按内存排序）")
    data = []
    for p in processes:
        data.append(
            {
                "PID": p["pid"],
                "进程名": p["name"],
                "CPU %": f"{p.get('cpu_percent', 0):.1f}",
                "内存 %": f"{p.get('memory_percent', 0):.1f}",
            }
        )
    st.dataframe(pd.DataFrame(data), use_container_width=True)


def render_network_chart(history):
    if not history:
        st.warning("暂无网络历史数据，请稍后刷新")
        return

    df = pd.DataFrame(history)
    df = df.sort_values("timestamp")

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=[b / (1024 * 1024) for b in df["bytes_sent"]],
            mode="lines",
            name="发送 (MB)",
            line=dict(color="#2ed573", width=2),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=[b / (1024 * 1024) for b in df["bytes_recv"]],
            mode="lines",
            name="接收 (MB)",
            line=dict(color="#1e90ff", width=2),
        )
    )

    fig.update_layout(
        title="网络流量趋势",
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        yaxis=dict(title="累计流量 (MB)"),
        xaxis=dict(showgrid=False),
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)


def main():
    from prometheus_client import start_http_server

    start_http_server(8000)

    interval, history_hours, refresh_seconds = render_sidebar()

    if "scheduler" not in st.session_state:
        scheduler = MetricsScheduler(interval=interval)
        scheduler.start()
        st.session_state["scheduler"] = scheduler

    current_scheduler = st.session_state["scheduler"]
    if current_scheduler.interval != interval:
        current_scheduler.stop()
        new_scheduler = MetricsScheduler(interval=interval)
        new_scheduler.start()
        st.session_state["scheduler"] = new_scheduler

    st.title("系统监控概览")
    metrics = get_all_metrics()
    render_overview(metrics)

    cpu_history = query_cpu_history(hours=history_hours)
    mem_history = query_memory_history(hours=history_hours)
    net_history = query_network_history(hours=history_hours)

    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        render_cpu_chart(cpu_history)
    with col_chart2:
        render_memory_chart(mem_history)

    render_network_chart(net_history)

    col_table1, col_table2 = st.columns(2)
    with col_table1:
        render_disk_table()
    with col_table2:
        render_process_table()

    st.caption(f"最后更新: {metrics['cpu']['timestamp']} | 采集间隔: {interval}s")


if __name__ == "__main__":
    main()
