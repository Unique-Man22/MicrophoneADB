"""
手机USB麦克风 - PC端接收程序
功能：接收手机通过ADB转发的音频流，并写入虚拟音频线作为系统麦克风

工作原理：
1. 接收手机音频流
2. 写入 VB-Cable 的 CABLE Input（输出设备）
3. 系统识别 CABLE Output 为输入麦克风设备
"""

import socket
import subprocess
import threading
import time
import sys
from queue import Queue, Empty

try:
    import pyaudio
except ImportError:
    print("错误：未安装pyaudio库")
    print("请运行: pip install pyaudio")
    sys.exit(1)

# ==================== 配置参数 ====================
HOST = '0.0.0.0'          # 监听地址
PORT = 8000               # 监听端口
SAMPLE_RATE = 16000       # 采样率
CHANNELS = 1              # 声道数（单声道）
SAMPLE_WIDTH = 2          # 采样宽度（16bit = 2字节）
CHUNK_SIZE = 4096         # 音频块大小
BUFFER_SIZE = 8192        # 音频缓冲区大小

# VB-Cable 设备名称（根据系统语言可能不同）
VB_CABLE_INPUT_NAMES = [
    'CABLE Input',           # 英文
    'CABLE Input (VB-Audio Virtual Cable)',
    'VB-Audio Cable Input',
    'VB-Cable Input',
    '线缆输入',               # 中文
    '线缆输入 (VB-Audio Virtual Cable)',
]

# 如果知道设备索引，可以直接指定（-1表示自动查找）
VB_CABLE_DEVICE_INDEX = -1

# ==================== 日志函数 ====================
def log(message, level="INFO"):
    """带时间戳的日志输出"""
    timestamp = time.strftime("%H:%M:%S")
    print(f"[{timestamp}] [{level}] {message}")

# ==================== ADB管理 ====================
class ADBManager:
    """ADB管理器：处理ADB反向代理和连接检测"""

    def __init__(self):
        self.connected = False

    def check_device(self):
        """检查ADB设备连接状态"""
        try:
            result = subprocess.run(
                ['adb', 'devices'],
                capture_output=True,
                text=True,
                timeout=5
            )
            lines = result.stdout.strip().split('\n')
            if len(lines) > 1 and 'device' in lines[1]:
                device_id = lines[1].split('\t')[0]
                log(f"检测到设备: {device_id}")
                return True
            return False
        except FileNotFoundError:
            log("ADB未找到，请确保已安装并配置环境变量", "ERROR")
            return False
        except subprocess.TimeoutExpired:
            log("ADB命令超时", "ERROR")
            return False

    def setup_reverse_proxy(self):
        """配置ADB反向代理"""
        try:
            # 先移除已有的转发
            subprocess.run(['adb', 'reverse', '--remove', f'tcp:{PORT}'],
                         capture_output=True, timeout=5)
            # 建立新的转发
            result = subprocess.run(
                ['adb', 'reverse', f'tcp:{PORT}', f'tcp:{PORT}'],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                log(f"ADB反向代理已配置: 端口{PORT}")
                return True
            else:
                log(f"ADB反向代理配置失败: {result.stderr.decode()}", "ERROR")
                return False
        except Exception as e:
            log(f"ADB配置异常: {e}", "ERROR")
            return False

# ==================== 音频播放器 ====================
class AudioPlayer:
    """音频播放器：将PCM数据写入VB-Cable虚拟音频线"""

    def __init__(self):
        self.audio = None
        self.stream = None
        self.running = False
        self.data_queue = Queue(maxsize=10)  # 音频数据队列
        self.device_index = None

    def find_vb_cable_device(self):
        """查找VB-Cable Input设备"""
        self.audio = pyaudio.PyAudio()
        device_count = self.audio.get_device_count()

        log("正在扫描音频设备...")
        output_devices = []

        for i in range(device_count):
            info = self.audio.get_device_info_by_index(i)
            if info['maxOutputChannels'] > 0:
                output_devices.append((i, info['name']))
                log(f"  输出设备 [{i}]: {info['name']}")

        # 如果指定了设备索引，直接使用
        if VB_CABLE_DEVICE_INDEX >= 0:
            if VB_CABLE_DEVICE_INDEX < device_count:
                log(f"使用指定设备索引: {VB_CABLE_DEVICE_INDEX}")
                return VB_CABLE_DEVICE_INDEX
            else:
                log(f"指定的设备索引 {VB_CABLE_DEVICE_INDEX} 无效", "ERROR")
                return None

        # 自动查找VB-Cable设备
        for device_index, device_name in output_devices:
            for target_name in VB_CABLE_INPUT_NAMES:
                if target_name.lower() in device_name.lower():
                    log(f"找到VB-Cable设备: [{device_index}] {device_name}")
                    return device_index

        log("未找到VB-Cable设备，将使用默认输出设备", "WARN")
        return None

    def init_audio(self):
        """初始化PyAudio和输出流"""
        try:
            # 查找VB-Cable设备
            self.device_index = self.find_vb_cable_device()

            if self.device_index is None:
                log("警告：未找到VB-Cable，音频将直接播放到扬声器", "WARN")
                log("请安装VB-Cable: https://vb-audio.com/Cable/", "WARN")
                device_index = None  # 使用默认设备
            else:
                device_index = self.device_index

            # 创建输出流
            stream_params = {
                'format': pyaudio.paInt16,
                'channels': CHANNELS,
                'rate': SAMPLE_RATE,
                'output': True,
                'frames_per_buffer': CHUNK_SIZE
            }

            if device_index is not None:
                stream_params['output_device_index'] = device_index

            self.stream = self.audio.open(**stream_params)

            if self.device_index is not None:
                log("音频流已连接到 VB-Cable Input")
                log("系统麦克风请选择: CABLE Output")
            else:
                log("音频流已连接到默认输出设备")

            return True
        except Exception as e:
            log(f"音频初始化失败: {e}", "ERROR")
            log("请确保已安装VB-Cable虚拟音频线", "ERROR")
            return False

    def start(self):
        """启动音频播放线程"""
        self.running = True
        self.thread = threading.Thread(target=self._play_loop, daemon=True)
        self.thread.start()
        log("音频播放线程已启动")

    def _play_loop(self):
        """音频播放循环"""
        while self.running:
            try:
                # 从队列获取数据（超时100ms）
                data = self.data_queue.get(timeout=0.1)
                self.stream.write(data)
            except Empty:
                continue
            except Exception as e:
                log(f"音频播放错误: {e}", "ERROR")
                break

    def write(self, data):
        """写入音频数据到队列"""
        try:
            self.data_queue.put_nowait(data)
        except:
            # 队列满时丢弃旧数据
            try:
                self.data_queue.get_nowait()
                self.data_queue.put_nowait(data)
            except:
                pass

    def stop(self):
        """停止播放"""
        self.running = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        if self.audio:
            self.audio.terminate()
        log("音频播放已停止")

# ==================== 主程序 ====================
def main():
    log("=" * 50)
    log("手机USB麦克风 - PC端接收程序")
    log("=" * 50)
    log("")
    log("工作原理：")
    log("  1. 接收手机音频流")
    log("  2. 写入 VB-Cable 的 CABLE Input（输出设备）")
    log("  3. 系统选择 CABLE Output 作为输入麦克风")
    log("")

    # 初始化ADB管理器
    adb = ADBManager()

    # 检查设备连接
    log("检查ADB设备连接...")
    if not adb.check_device():
        log("未检测到ADB设备，请确保手机已连接并开启USB调试", "ERROR")
        return

    # 配置ADB反向代理
    log("配置ADB反向代理...")
    if not adb.setup_reverse_proxy():
        return

    # 初始化音频播放器
    player = AudioPlayer()
    if not player.init_audio():
        return

    player.start()

    # 创建Socket服务器
    log(f"启动Socket服务器，监听端口 {PORT}...")
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind((HOST, PORT))
        server_socket.listen(1)
        log("等待手机连接...")

        # 接受连接
        client_socket, addr = server_socket.accept()
        log(f"手机已连接: {addr}")

        # 接收音频数据
        total_bytes = 0
        start_time = time.time()

        while True:
            data = client_socket.recv(CHUNK_SIZE)
            if not data:
                log("连接已断开", "WARN")
                break

            # 写入音频播放器
            player.write(data)

            # 统计
            total_bytes += len(data)
            if total_bytes % (SAMPLE_RATE * SAMPLE_WIDTH * 10) == 0:
                elapsed = time.time() - start_time
                rate = total_bytes / elapsed / 1024
                log(f"已接收: {total_bytes/1024:.1f}KB, 速率: {rate:.1f}KB/s")

    except KeyboardInterrupt:
        log("\n用户中断，正在停止...")
    except Exception as e:
        log(f"异常: {e}", "ERROR")
    finally:
        client_socket.close()
        server_socket.close()
        player.stop()
        log("程序已退出")

if __name__ == "__main__":
    main()
