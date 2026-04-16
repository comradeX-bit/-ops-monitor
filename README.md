# Ops Monitor - 运维监控平台

基于 Python + Streamlit + Prometheus + Grafana 的轻量级运维监控平台，支持实时系统指标采集、历史数据存储和可视化展示。

## 功能特性

- **实时系统监控**：CPU、内存、磁盘、网络流量
- **历史数据存储**：SQLite 持久化存储，支持自定义时间范围查询
- **可视化仪表盘**：Streamlit 交互式面板 + Grafana 专业图表
- **进程监控**：Top 10 内存占用进程列表
- **Prometheus 集成**：标准指标导出，兼容 Prometheus 生态
- **后台采集调度**：可配置采集间隔（1-60秒）

## 技术栈

| 组件 | 技术 |
|---|---|
| 数据采集 | Python + psutil |
| Web 仪表盘 | Streamlit + Plotly |
| 数据库 | SQLite |
| 指标导出 | prometheus_client |
| 可视化 | Grafana + Prometheus |

## 快速开始

### 环境要求

- Python 3.8+
- Docker（用于 Prometheus + Grafana）

### 安装

```bash
git clone https://github.com/your-username/ops-monitor.git
cd ops-monitor
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 启动

**方式一：仅 Streamlit 仪表盘**

```bash
streamlit run app.py
```

访问 http://localhost:8501

**方式二：Streamlit + Prometheus + Grafana**

```bash
# 终端 1：启动 Streamlit（同时启动 Prometheus 指标导出 :8000）
streamlit run app.py

# 终端 2：启动 Prometheus + Grafana
docker compose up -d
```

| 服务 | 地址 | 说明 |
|---|---|---|
| Streamlit | http://localhost:8501 | 轻量级仪表盘 |
| Grafana | http://localhost:3000 | 专业仪表盘 (admin/admin123) |
| Prometheus | http://localhost:9090 | 指标查询 |
| Metrics | http://localhost:8000/metrics | Prometheus 指标端点 |

## 项目结构

```
ops-monitor/
├── app.py                          # Streamlit 主应用
├── requirements.txt                # Python 依赖
├── docker-compose.yml              # Docker Compose 配置
├── data/
│   └── monitor.db                  # SQLite 数据库（自动生成）
├── modules/
│   ├── __init__.py
│   ├── collector.py                # 系统指标采集
│   ├── database.py                 # 数据库存储与查询
│   ├── scheduler.py                # 后台定时采集调度
│   └── prometheus_exporter.py      # Prometheus 指标导出
└── docker/
    ├── prometheus/
    │   └── prometheus.yml          # Prometheus 配置
    └── grafana/
        └── provisioning/
            ├── datasources/        # 数据源配置
            └── dashboards/         # 预置仪表盘
```

## Prometheus 指标

| 指标名 | 说明 |
|---|---|
| `ops_monitor_cpu_percent` | CPU 使用率 (%) |
| `ops_monitor_load_avg_1` | 1 分钟负载均衡 |
| `ops_monitor_load_avg_5` | 5 分钟负载均衡 |
| `ops_monitor_load_avg_15` | 15 分钟负载均衡 |
| `ops_monitor_memory_percent` | 内存使用率 (%) |
| `ops_monitor_memory_used_bytes` | 已用内存 (bytes) |
| `ops_monitor_memory_total_bytes` | 总内存 (bytes) |
| `ops_monitor_swap_percent` | Swap 使用率 (%) |
| `ops_monitor_network_bytes_sent` | 网络发送总量 (bytes) |
| `ops_monitor_network_bytes_recv` | 网络接收总量 (bytes) |

## License

MIT
