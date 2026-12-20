# 圣诞星光列车 🎄

一部可以写进朋友名字的 22.5 秒圣诞短片。跟着 1225 号小火车，从雪地铁轨穿过彩球上的金色雪花，去看树顶的星星点亮整片夜空。

![圣诞星光列车电影海报](poster.jpg)

## 送给朋友

**[下载离线定制工具](https://github.com/Howling202524/christmas-starlight-express/raw/refs/heads/main/index.html)**，用电脑上的 Chrome 或 Edge 打开下载的 HTML 文件。选择「竖屏 9:16」或「横屏 16:9」，填写祝福后点「预览片尾」。切换比例会保留播放进度、文字和显示设置，贺卡、动图和音乐电影都按当前比例导出。

「送给」和「署名」各有一个独立开关，默认都显示。关闭后输入框仍保留文字，预览与导出会隐藏对应名字。隐藏的收件人也不会出现在文件名中。

定制电影长 22.5 秒，横屏为 1280 × 720，竖屏为 720 × 1280，均为 30 fps。内容在本机处理，无需登录。

| 成品 | 规格 |
| --- | --- |
| [轻量版](https://github.com/Howling202524/christmas-starlight-express/raw/refs/heads/main/mobile.mp4) | 720 × 1280 · 30 fps · 9.7 MB |
| [高清竖屏版](https://github.com/Howling202524/christmas-starlight-express/raw/refs/heads/main/portrait.mp4) | 1080 × 1920 · 60 fps · 24.6 MB |
| [宽银幕版](https://github.com/Howling202524/christmas-starlight-express/raw/refs/heads/main/wide.mp4) | 1920 × 1080 · 30 fps · 22.4 MB |
| [极光烟花动图](christmas.gif) | 6.4 秒循环 |
| [4K 海报](poster.jpg) | 3840 × 2160 |

## 制作

松枝、彩球、缎带、蒸汽火车和雪村由 Python 生成三维网格。ModernGL 和 GLSL 负责光照、景深、粒子和镜头运动。配乐使用 NumPy 和 SciPy 合成。横屏和竖屏各有独立构图。

### 渲染单帧

在支持 OpenGL 4.3 的 Windows 电脑上，使用 Python 3.14 和 PowerShell，从仓库根目录运行以下命令。片名字形贴图已包含在源码中。

```powershell
Set-Location src
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:PYTHONPATH = (Get-Location).Path
python tree.py
python train.py
python stage.py
Set-Location cine
python hero.py
python film.py 720 4 19.386
```

### 合成短片

沿用上一步的环境和目录。两种构图都需要逐帧渲染，建议先检查单帧效果。

```powershell
python orchestra.py
python mix.py score-b.wav 1.017 .87 .686 .986 .663
python deliver.py portrait 60 6
python distribute.py portrait
python deliver.py landscape 30 6
python distribute.py wide
```

### 重新打包贺卡

安装 Node.js 后在 src 目录运行 npm ci。在 src/cine 目录中运行下列命令。也可直接从仓库中的离线页面提取媒体文件，跳过三维渲染。

```powershell
python unpack.py
node build.cjs
```

打包结果写入仓库根目录的 index.html，可单独使用。

若需重新生成横屏模板，在完成横屏渲染后运行以下命令。

```powershell
python wide_assets.py tail landscape-master.mp4
python wide_assets.py cover
python wide_assets.py loop
node customgif.cjs wide
node build.cjs
```

编辑器使用 Mediabunny、gifenc 和 esbuild，第三方许可说明包含在离线文件内。
