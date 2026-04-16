import threading
import time
import logging

logger = logging.getLogger(__name__)


class MetricsScheduler:
    def __init__(self, interval=5):
        self.interval = interval
        self._running = False
        self._thread = None

    def _collect_loop(self):
        from modules.collector import (
            get_cpu_metrics,
            get_memory_metrics,
            get_network_metrics,
        )
        from modules.database import (
            save_cpu_metrics,
            save_memory_metrics,
            save_network_metrics,
        )

        while self._running:
            try:
                cpu = get_cpu_metrics()
                mem = get_memory_metrics()
                net = get_network_metrics()

                save_cpu_metrics(cpu)
                save_memory_metrics(mem)
                save_network_metrics(net)

                from modules.prometheus_exporter import update_prometheus_metrics

                update_prometheus_metrics(
                    {
                        "cpu": cpu,
                        "memory": mem,
                        "network": net,
                    }
                )

                logger.info(
                    f"Metrics collected: CPU={cpu['cpu_percent']}%, MEM={mem['memory_percent']}%"
                )
            except Exception as e:
                logger.error(f"Collection error: {e}")

            time.sleep(self.interval)

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._collect_loop, daemon=True)
        self._thread.start()
        logger.info(f"Scheduler started (interval={self.interval}s)")

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=10)
        logger.info("Scheduler stopped")
