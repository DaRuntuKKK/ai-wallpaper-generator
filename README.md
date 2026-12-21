# AI 娘化立绘桌面壁纸生成器

> **授权声明（请先读这段）**
>
> 本项目生成的壁纸使用了 **CC BY-NC-SA 4.0** 授权的第三方立绘素材：
>
> - **作者**：上善无形（DeepSeek 鲸鱼娘原始形象）、ZipZipPipe（二次设计及各角色设定）
> - **出处**：[FishArchive 角色立绘图鉴](https://fisharchive.cc/characters)
> - **协议**：[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
> - **限制**：仅限个人非商业使用；对外分享必须保留署名、禁止商用、相同方式共享。
>
> 完整署名与出处见 [`out/授权说明 CREDITS.txt`](out/授权说明%20CREDITS.txt)。

把 8 家 AI 品牌的娘化立绘，合成 1920×1080 桌面壁纸。背景、配色、排版为自制；立绘仅做抠底去白，未改动画面内容。提供「带品牌图标 + 模型名」和「纯画面」两种版本。

![预览](out/preview-全角色.png)

## 角色一览

| 标识 | 厂商 | 角色设定 | 副标 |
| --- | --- | --- | --- |
| Claude | Anthropic | 橙毛大小姐 · 小C | 理工系　规矩最多 |
| DeepSeek | 深度求索 | 鲸鱼娘 · 大肥鱼 | 夜港　摸鱼中 |
| ChatGPT | OpenAI | 白龙娘 | 银鳞　稳稳接住你 |
| Gemini | Google DeepMind | 猫耳双子 | 四色光　常常降智 |
| GLM | 智谱 AI | 狐狸娘 | 黑书　规矩很多 |
| Grok | xAI | 哥特斧娘 | 黑红　口无遮拦 |
| Kimi | 月之暗面 | 月光少女 | 长文　慢慢读 |
| Qwen | 阿里通义 | 古风折扇 | 蓝白　开源劳模 |

## 快速开始

### 依赖

```bash
pip install -r requirements.txt
```

- Python 3.x（开发时使用 3.13）
- 系统字体：`segoeuil.ttf`、`Dengl.ttf`、`bahnschrift.ttf`（Windows 自带，路径由 `WINDIR` 环境变量自动推导）
- 仓库内字体：`fonts/Inter-var.ttf`、`fonts/Manrope-var.ttf`（SIL OFL 1.1）
- 品牌图标 PNG 已随仓库提供；**仅当需要从 SVG 重新生成图标时**才需要 Node.js 与 `npm install`（`@resvg/resvg-js`）

### 生成壁纸

```bash
python make_wall.py              # 生成全部 8 张（每张各出 logo / clean 两版）
python make_wall.py claude qwen  # 只生成指定角色
```

产物写入 `out/`：

- `wall-<角色>.png`：带官方品牌图标与模型名
- `wall-<角色>-clean.png`：纯画面，无任何文字

## 壁纸切换

项目里有两套切换机制（历史演进留存，按需取用）：

1. **每日轮换**（`_每日轮换.py` + `install_task.py`）：用 `SystemParametersInfoW` 直接设置壁纸，注册 Windows 计划任务每天 08:00 换一张，状态记在 `_壁纸状态.json`。
2. **原生幻灯片**（`final_slideshow.py` + `set_slideshow.py`）：用 `IDesktopWallpaper` COM 接口指定 8 张图，间隔 24 小时循环。

所有路径都集中在 `config.py`，默认相对本项目，clone 下来即可用：

- **壁纸目录**默认是项目内 `out/`（即 `make_wall.py` 的生成产物）。
- 想部署到别处（如桌面目录），二选一，无需改源码：
  - 环境变量：`set AI_WALLPAPER_DIR=D:\你的壁纸目录`
  - 命令行参数：`python _每日轮换.py --dir D:\你的壁纸目录`
- **Python 解释器**默认取当前解释器对应的 `pythonw.exe`；需要指定时用环境变量 `AI_PYTHONW`。
- `install_task.py` 注册计划任务时，会把当前壁纸目录通过 `--dir` 写进任务参数，不依赖开机时的环境变量。

## 项目结构

```
.
├── config.py             # 集中配置：壁纸目录、Python 解释器路径
├── requirements.txt      # Python 依赖列表
├── make_wall.py          # 主生成器：抠白底 / 主色提取 / 背景光效 / 排版合成
├── logos.py              # 品牌图标：按墨迹包围盒归一化，按品牌色上色
├── marks.py              # 早期标记脚本（保留）
├── render_logos.js       # 从 logo/*.svg 重新生成 logo/*.png（需 Node + @resvg/resvg-js）
├── _每日轮换.py           # 每日切换壁纸
├── install_task.py       # 注册 Windows 计划任务
├── set_slideshow.py      # IDesktopWallpaper COM 封装
├── final_slideshow.py    # 设置为原生幻灯片放映
├── test_cycle.py         # 实测轮换顺序
├── src/                  # 8 张原始立绘 webp（CC BY-NC-SA 素材）
├── logo/                 # 品牌图标 SVG 与 PNG
├── fonts/                # Inter / Manrope 可变字体（SIL OFL 1.1）
└── out/
    ├── 授权说明 CREDITS.txt # 完整署名与出处（请随分发保留）
    └── *.png / *.zip        # 生成产物，未纳入版本控制
```

## 授权与出处

| 内容 | 来源 | 许可 |
| --- | --- | --- |
| 角色立绘 | 上善无形 / ZipZipPipe，经 [FishArchive](https://fisharchive.cc/characters) | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) |
| 品牌图标 | 各公司官方 VI 资源，经 [@lobehub/icons-static-svg](https://github.com/lobehub/icons-static-svg) 打包 | 各公司商标，未修改形状，仅按品牌色上色并缩放 |
| Inter / Manrope 字体 | — | SIL Open Font License 1.1 |

背景、配色、排版为本项目自制。

## 使用限制

- **禁止任何商业用途**：包括商用壁纸站、周边、付费内容。
- **对外分享须署名**：发帖、打包上传时，请把 `out/授权说明 CREDITS.txt` 一起附上，或在使用处注明上述作者与协议。
- **相同方式共享**：基于本项目立绘的演绎作品，须以 CC BY-NC-SA 4.0 同协议分享。
- **禁止去掉署名后再分发**：画面内的署名文字虽已按原要求移除，但署名义务通过随附 CREDITS 文件履行；分发时不得连 CREDITS 一起去掉。

## 商标声明

Claude 星芒、OpenAI 绳结、Google Gemini 四角星、xAI Grok、DeepSeek 鲸鱼、月之暗面 Kimi、阿里通义 Qwen、智谱 Z.ai 等图形均为各公司所有之商标，此处仅作个人桌面标识用途，不代表任何隶属或背书关系。

## 许可

本项目整体按 **CC BY-NC-SA 4.0** 授权（因包含同协议素材，演绎作品须同协议共享）。完整法律文本见 [LICENSE](LICENSE) 及 [官方页面](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode)。
