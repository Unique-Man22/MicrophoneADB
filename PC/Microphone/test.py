import socket
import wave

# 创建TCP服务器
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(('0.0.0.0', 8000))
server_socket.listen(1)
print("等待手机连接...")

client_socket, addr = server_socket.accept()
print(f"已连接：{addr}")

# 配置WAV文件参数
sample_rate = 16000
num_channels = 1
bits_per_sample = 16

# 打开WAV文件用于保存
with wave.open('recorded_audio.wav', 'wb') as wav_file:
    wav_file.setnchannels(num_channels)
    wav_file.setsampwidth(bits_per_sample // 8)
    wav_file.setframerate(sample_rate)

    # 接收并保存音频数据
    try:
        while True:
            data = client_socket.recv(4096)
            if not data:
                break
            wav_file.writeframes(data)
    except KeyboardInterrupt:
        print("停止录制")

client_socket.close()
server_socket.close()