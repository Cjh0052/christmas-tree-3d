@echo off
cd /d "C:\Users\CJH\Doubao\chats\2026-12-19\new-chat-2"
start http://localhost:8000/code_viewer.html
py -3.12 -m http.server 8000

