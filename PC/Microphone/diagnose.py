"""
快速诊断脚本 - 检查VB-Cable和音频设备配置
"""

import sys

try:
    import pyaudio
except ImportError:
    print("错误：未安装pyaudio")
    print("请运行: pip install pyaudio")
    sys.exit(1)

def main():
    print("=" * 60)
    print("VB-Cable 音频设备诊断")
    print("=" * 60)
    print()

    p = pyaudio.PyAudio()
    device_count = p.get_device_count()

    print(f"系统共有 {device_count} 个音频设备\n")

    vb_cable_input_found = False
    vb_cable_output_found = False
    vb_cable_input_index = -1
    vb_cable_output_index = -1

    # 输入设备（麦克风）
    print("【输入设备（麦克风）】")
    print("-" * 60)
    for i in range(device_count):
        info = p.get_device_info_by_index(i)
        if info['maxInputChannels'] > 0:
            device_name = info['name']
            print(f"[{i}] {device_name}")
            print(f"    输入声道: {info['maxInputChannels']}")
            print(f"    默认采样率: {info['defaultSampleRate']}")

            # 检查是否是VB-Cable Output
            if 'cable' in device_name.lower() and 'output' in device_name.lower():
                vb_cable_output_found = True
                vb_cable_output_index = i
                print("    ✅ 这是 VB-Cable Output（虚拟麦克风）")
            print()

    # 输出设备（扬声器）
    print("【输出设备（扬声器）】")
    print("-" * 60)
    for i in range(device_count):
        info = p.get_device_info_by_index(i)
        if info['maxOutputChannels'] > 0:
            device_name = info['name']
            print(f"[{i}] {device_name}")
            print(f"    输出声道: {info['maxOutputChannels']}")
            print(f"    默认采样率: {info['defaultSampleRate']}")

            # 检查是否是VB-Cable Input
            if 'cable' in device_name.lower() and 'input' in device_name.lower():
                vb_cable_input_found = True
                vb_cable_input_index = i
                print("    ✅ 这是 VB-Cable Input（程序需要写入此设备）")
            print()

    # 诊断结果
    print("=" * 60)
    print("【诊断结果】")
    print("=" * 60)

    if vb_cable_input_found and vb_cable_output_found:
        print("✅ VB-Cable 安装正确！")
        print()
        print("配置建议：")
        print(f"1. 在 pc_receiver.py 中设置:")
        print(f"   VB_CABLE_DEVICE_INDEX = {vb_cable_input_index}")
        print()
        print("2. 系统麦克风设置:")
        print(f"   选择设备 [{vb_cable_output_index}] CABLE Output")
        print()
        print("3. 运行程序:")
        print("   python pc_receiver.py")
    elif vb_cable_input_found:
        print("⚠️  只找到 VB-Cable Input，缺少 VB-Cable Output")
        print("建议：重新安装 VB-Cable 并重启电脑")
    elif vb_cable_output_found:
        print("⚠️  只找到 VB-Cable Output，缺少 VB-Cable Input")
        print("建议：重新安装 VB-Cable 并重启电脑")
    else:
        print("❌ 未找到 VB-Cable 设备")
        print()
        print("解决步骤：")
        print("1. 下载 VB-Cable: https://vb-audio.com/Cable/")
        print("2. 安装并重启电脑")
        print("3. 运行此脚本再次检查")

    p.terminate()

if __name__ == "__main__":
    main()
