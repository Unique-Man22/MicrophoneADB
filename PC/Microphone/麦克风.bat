@echo off

echo -----------------E:\OpenSourceProject\Microphone---------------------
cd /d "E:\OpenSourceProject\Microphone"

echo -------------------------执行adb反向代理------------------------------
adb reverse tcp:8000 tcp:8000

echo ---------------------------查看转发列表--------------------------------
adb reverse --list

echo ---------------------------延迟0.5秒-----------------------------------
ping -n 1 -w 500 127.0.0.1 >nul

echo ------------------------运行pc_receiver.py----------------------------
python pc_receiver.py

echo -------------------------关闭adb反向代理------------------------------
adb reverse --remove tcp:8000
echo -----------------------成功关闭adb反向代理----------------------------

pause






