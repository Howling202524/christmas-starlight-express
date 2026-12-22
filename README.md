# 圣诞星光列车 🎄

把朋友的头像挂在 1225 号小火车上，选一场烟花，写下圣诞祝福。用浏览器就能做出一部 22.5 秒的音乐短片，导出 MP4 后可以直接发给朋友。

**[下载离线定制工具（index.html，约 80 MB）](https://github.com/Howling202524/christmas-starlight-express/releases/latest/download/index.html)**

下载后，用电脑上的 Chrome 或 Edge 打开 `index.html`。视频、音乐和编辑器都在这一个文件里。无需安装或登录，头像和祝福都在本机处理。

如果直接下载没有开始，可打开[发布页](https://github.com/Howling202524/christmas-starlight-express/releases/latest)，在 **Assets** 下点击 `index.html`。也可以[下载完整项目 ZIP](https://github.com/Howling202524/christmas-starlight-express/archive/refs/heads/main.zip)，解压后打开项目文件夹里的 `index.html`。

![圣诞星光列车电影海报](poster.jpg)

## 制作一部送给朋友的电影

1. **选择画幅**　手机观看选「竖屏 9:16」，电脑或电视观看选「横屏 16:9」。切换时会保留播放进度和定制内容。
2. **挂上头像**　展开「车厢悬挂相框」，点击「选择头像」，调整照片的缩放、位置和相框内饰。点击「播放特写」查看效果。列车绕回树下时，相框也会随车出现。
3. **搭配烟花**　展开「烟花秀」，从 5 套预设中选择一套，或自由组合 20 种花样。调整配色、密度、大小和拖尾后，点击「预览烟花秀」。想换一组燃放顺序，点击「重新编排」。
4. **写下祝福**　填写「送给」「署名」和「圣诞祝福」，点击「预览片尾」。收件人和署名可以分别隐藏，隐藏后仍会保留输入内容。
5. **导出电影**　点击「导出电影」，保持页面打开，等待 MP4 保存完成。竖屏为 720 × 1280，横屏为 1280 × 720，均为 30 fps。

要保留相框特写、烟花编排和音乐，请选择「导出电影」。也可以用「保存贺卡」生成静态图片，或用「保存动图」生成带祝福文字的循环 GIF。

## 直接欣赏原版

| 成品 | 规格 |
| --- | --- |
| [轻量版](https://github.com/Howling202524/christmas-starlight-express/raw/refs/heads/main/mobile.mp4) | 720 × 1280 · 30 fps · 9.7 MB |
| [高清竖屏版](https://github.com/Howling202524/christmas-starlight-express/raw/refs/heads/main/portrait.mp4) | 1080 × 1920 · 60 fps · 24.6 MB |
| [宽银幕版](https://github.com/Howling202524/christmas-starlight-express/raw/refs/heads/main/wide.mp4) | 1920 × 1080 · 30 fps · 22.4 MB |
| [极光烟花动图](christmas.gif) | 6.4 秒循环 |
| [4K 海报](poster.jpg) | 3840 × 2160 |

## 从源码构建

松枝、彩球、缎带、蒸汽火车、悬挂相框和雪村由 Python 生成三维网格。ModernGL 和 GLSL 负责光照、景深、粒子和镜头运动。配乐使用 NumPy 和 SciPy 合成。横屏和竖屏各有独立构图。

`pendant.py` 渲染相框、挂链和铃铛，并逐帧记录照片的位置与透视。`effects.js` 将用户选择的头像映射到相框内，再按选定的节奏叠加烟花。更换头像和烟花时，浏览器可以直接复用已渲染的场景。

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

### 重新打包离线工具

只修改编辑器界面、头像裁剪或烟花效果时，可以复用仓库中已有的渲染素材。安装 Python 和 Node.js 后，从仓库根目录运行以下命令。

```powershell
Set-Location src
npm ci
Set-Location cine
python unpack.py
node build.cjs
```

`unpack.py` 会保留已有的媒体文件。`node build.cjs` 会重新生成仓库根目录的 `index.html`。

### 重新渲染悬挂相框

如需修改相框模型或镜头，先完成「渲染单帧」中的场景准备，并运行 `python unpack.py` 提取原片。确保 PowerShell 能直接调用 `ffmpeg`，然后在 `src/cine` 中执行以下命令。

```powershell
python pendant.py
python pendant.py wide
node build.cjs
```

### 重新生成横屏模板

完成横屏渲染后，在 `src/cine` 中运行以下命令。

```powershell
python wide_assets.py tail landscape-master.mp4
python wide_assets.py cover
python pendant.py wide
python wide_assets.py loop
node customgif.cjs wide
node build.cjs
```

编辑器使用 Mediabunny、gifenc 和 esbuild，第三方许可说明包含在离线文件内。
