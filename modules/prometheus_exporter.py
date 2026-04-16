import time
import threading
from prometheus_client import Gauge, start_http_server, REGISTRY

cpu_gauge = Gauge("ops_monitor_cpu_percent", "CPU usage percentage")
load_avg_1_gauge = Gauge("ops_monitor_load_avg_1", "1-minute load average")
load_avg_5_gauge = Gauge("ops_monitor_load_avg_5", "5-minute load average")
load_avg_15_gauge = Gauge("ops_monitor_load_avg_15", "15-minute load average")

memory_percent_gauge = Gauge("ops_monitor_memory_percent", "Memory usage percentage")
memory_used_gauge = Gauge("ops_monitor_memory_used_bytes", "Memory used in bytes")
memory_total_gauge = Gauge("ops_monitor_memory_total_bytes", "Memory total in bytes")
swap_percent_gauge = Gauge("ops_monitor_swap_percent", "Swap usage percentage")

network_sent_gauge = Gauge("ops_monitor_network_bytes_sent", "Total bytes sent")
network_recv_gauge = Gauge("ops_monitor_network_bytes_recv", "Total bytes received")


def update_prometheus_metrics(metrics):
    cpu = metrics["cpu"]
    mem = metrics["memory"]
    net = metrics["network"]

    cpu_gauge.set(cpu["cpu_percent"])
    load_avg_1_gauge.set(cpu["load_avg_1"] or 0)
    load_avg_5_gauge.set(cpu["load_avg_5"] or 0)
    load_avg_15_gauge.set(cpu["load_avg_15"] or 0)

    memory_percent_gauge.set(mem["memory_percent"])
    memory_used_gauge.set(mem["memory_used"])
    memory_total_gauge.set(mem["memory_total"])
    swap_percent_gauge.set(mem["swap_percent"])

    network_sent_gauge.set(net["bytes_sent"])
    network_recv_gauge.set(net["bytes_recv"])
