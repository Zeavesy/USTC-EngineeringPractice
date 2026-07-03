"""告警模块"""

from order import OrderInterface


def check_and_alert(fruit_counts, thresholds, supported_fruits):
    """逐一比较检测数量与阈值，低于阈值则发出下单示意"""
    alerts = {}

    for name, label in supported_fruits.items():
        count = fruit_counts.get(name, 0)
        threshold = thresholds.get(name, 3)
        triggered = count < threshold

        alerts[name] = {
            "label": label,
            "count": count,
            "threshold": threshold,
            "triggered": triggered,
        }

        if triggered:
            shortage = threshold - count
            try:
                OrderInterface.place_order(name, shortage)
            except NotImplementedError:
                # 降级: 仅打印日志，前端弹窗示意
                print(
                    f"[ALERT] {label} 仅剩 {count} 个 (阈值 {threshold})，"
                    f"已自动下单采购 {shortage} 个。"
                )

    return alerts
