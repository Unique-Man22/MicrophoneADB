# MicrophoneADB

## 项目简介
MicrophoneADB是一个通过ADB反向代理技术实现将手机音频作为PC系统麦克风的工具。它解决了PC无麦克风或需要临时使用高质量手机麦克风的问题，核心优势包括低延迟、无需网络、即插即用和跨应用兼容。

## 功能特性
- **ADB反向代理**：通过USB连接手机与PC，无需Wi-Fi网络
- **虚拟音频线集成**：支持VB-Cable虚拟音频设备，将手机音频转为系统麦克风
- **实时音频流**：低延迟传输，适合语音通话、直播等场景
- **自动设备检测**：自动识别VB-Cable设备和ADB连接状态
- **状态监控**：实时显示接收数据量和传输速率
- **多语言支持**：自动适配中英文系统环境

## 环境依赖
- **操作系统**：Windows 10/11
- **Python版本**：3.6及以上
- **必备工具**：
  - ADB（Android Debug Bridge）
  - VB-Cable虚拟音频线
- **Python依赖库**：
  ```bash
  pip install pyaudio>=0.2.11
  ```

## 安装部署
### 1. 克隆仓库
```bash
 git clone https://github.com/Unique-Man22/MicrophoneADB.git
```

### 2. 安装Python依赖
```bash
 pip install -r requirements.txt
```

### 3. 安装VB-Cable
1. 下载VB-Cable驱动包（VBCABLE_Driver_Pack45.zip）
2. 解压并运行安装程序
3. 重启电脑生效

### 4. 配置ADB
1. 确保手机开启USB调试模式
2. 连接手机到PC，验证ADB连接：
   ```bash
   adb devices
   ```

## 使用教程
### 快速启动
1. 双击运行`麦克风.bat`批处理文件
2. 程序会自动配置ADB反向代理并启动接收服务
3. 在PC系统设置中选择"CABLE Output"作为默认麦克风

### 手动启动
1. 配置ADB反向代理：
   ```bash
   adb reverse tcp:8000 tcp:8000
   ```
2. 启动接收程序：
   ```bash
   python pc_receiver.py
   ```

## 目录结构
```
MicrophoneADB
├── PC/Microphone
│   ├── pc_receiver.py       # 主程序：接收音频流并写入虚拟音频线
│   ├── requirements.txt     # Python依赖列表
│   ├── 麦克风.bat           # 快速启动批处理文件
│   ├── VBCABLE_Driver_Pack45.zip # VB-Cable驱动包
│   ├── test.py              # 测试脚本
│   ├── diagnose.py          # 诊断工具
│   └── README.md            # 项目说明文档
└── Android studio
    ├── app-release.apk      # Android端APK
    └── My_Microphone.zip    # Android项目源码
```

## 常见问题 FAQ
### Q1: ADB命令未找到
- 确保ADB已添加到系统环境变量
- 或在批处理文件中使用ADB完整路径

### Q2: 未找到VB-Cable设备
- 确认VB-Cable已正确安装并重启电脑
- 检查系统音频设备列表是否有"CABLE Input"和"CABLE Output"

### Q3: 连接断开或无音频
- 检查手机USB调试是否保持开启
- 重新插拔USB线
- 重启ADB服务：`adb kill-server && adb start-server`

### Q4: 音频延迟过高
- 尝试减小`CHUNK_SIZE`参数（在pc_receiver.py中）
- 确保USB连接稳定

## 许可证
本项目采用MIT许可证，详情请见LICENSE文件。
本项目仅供学习和研究使用。如需商业使用，请联系作者获取授权。

## 免责声明
本项目为开源工具，使用时请遵守相关法律法规，不得用于非法用途。作者不对使用本工具产生的任何后果负责。