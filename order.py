"""电商下单接口 (预留)"""


class OrderInterface:
    @staticmethod
    def place_order(fruit_name, quantity):
        """发起下单请求，返回订单凭证"""
        raise NotImplementedError("电商下单功能尚未实现")

    @staticmethod
    def query_order(order_id):
        """查询订单状态"""
        raise NotImplementedError("电商下单功能尚未实现")
