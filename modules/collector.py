import psutil
import time
from datetime import datetime


def get_cpu_metrics():
    return {
        "timestamp": datetime.now().isoformat(),
        "cpu_percent": psutil.cpu_percent(interval=1),
        "cpu_count": psutil.cpu_count(),
        "cpu_count_logical": psutil.cpu_count(logical=True),
        "load_avg_1": round(psutil.getloadavg()[0], 2) if hasattr(psutil, "getloadavg") else None,
        "load_avg_5": round(psutil.getloadavg()[1], 2) if hasattr(psutil, "getloadavg") else None,
        "load_avg_15": round(psutil.getloadavg()[2], 2) if hasattr(psutil, "getloadavg") else None,
    }


def get_memory_metrics():
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "timestamp": datetime.now().isoformat(),
        "memory_total": mem.total,
        "memory_used": mem.used,
        "memory_available": mem.available,
        "memory_percent": mem.percent,
        "swap_total": swap.total,
        "swap_used": swap.used,
        "swap_percent": swap.percent,
    }


def get_disk_metrics():
    disks = []
    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            disks.append({
                "timestamp": datetime.now().isoformat(),
                "device": partition.device,
                "mountpoint": partition.mountpoint,
                "fstype": partition.fstype,
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
                "percent": usage.percent,
            })
        except PermissionError:
            continue
    return disks


def get_network_metrics():
    net_io = psutil.net_io_counters()
    return {
        "timestamp": datetime.now().isoformat(),
        "bytes_sent": net_io.bytes_sent,
        "bytes_recv": net_io.bytes_recv,
        "packets_sent": net_io.packets_sent,
        "packets_recv": net_io.packets_recv,
    }


def get_process_metrics(top_n=10):
    processes = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            info = proc.info
            processes.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    processes.sort(key=lambda p: p.get("memory_percent", 0) or 0, reverse=True)
    return processes[:top_n]


def get_all_metrics():
    return {
        "cpu": get_cpu_metrics(),
        "memory": get_memory_metrics(),
        "disk": get_disk_metrics(),
        "network": get_network_metrics(),
    }
