"""摄像头实时流接口 (预留)"""


class CameraInterface:
    @staticmethod
    def start_stream(source=0):
        """启动摄像头采集，逐帧送入检测器"""
        raise NotImplementedError("摄像头接入功能尚未实现")

    @staticmethod
    def stop_stream():
        """停止采集"""
        raise NotImplementedError("摄像头接入功能尚未实现")
