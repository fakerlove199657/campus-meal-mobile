# 基于 Python 的校园餐食推荐与营养搭配系统（手机 App 版）

使用 Python Kivy 开发，不依赖浏览器和服务器，支持新增菜品、修改价格、推荐、营养搭配和本地收藏。

## 电脑预览

```cmd
python -m pip install kivy
python main.py
```

## 生成安卓 APK

1. 将当前 `campus_meal_mobile` 文件夹上传到 GitHub 仓库。
2. 进入仓库 `Actions` → `Build Android APK` → `Run workflow`。
3. 等待约 15 到 30 分钟。
4. 下载 `campus-meal-apk` 构建产物。
5. 解压后把 APK 发送到手机安装。
6. 安装后直接从桌面使用，支持离线运行和数据保存。
