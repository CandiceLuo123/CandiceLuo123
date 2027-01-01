# scripts/build

生成 `assets/` 里自托管装饰 SVG 的脚本。

| 脚本 | 产物 |
| --- | --- |
| `build_banner.py` | `assets/banner-light.svg`、`assets/banner-dark.svg`（终端风主视觉） |
| `build_toolbox.py` | `assets/toolbox-light.svg`、`assets/toolbox-dark.svg`（技术栈卡片；图标路径来自 `toolbox_icons.json`，可离线重建） |
| `make_script_fonts.py` | 重新生成 `scripts/fonts/` 的字体子集（banner 与统计卡文案改动时需要） |
| `svgkit.py` | 公共工具：字体子集、Chrome 截图预览 |

`assets/stats-{light,dark}.svg`（数据概览）、`assets/rhythm-{light,dark}.svg`（贡献节奏）与 `assets/contrib-{light,dark}.svg`（开源足迹）由根目录的 `scripts/update_stats.py` 生成，每天由 GitHub Actions 自动刷新（开源足迹通过 GraphQL 读取最近 12 个月合并的 PR，按仓库 Star 排序取前 3）；修改它们的文案时记得同步更新 `make_script_fonts.py` 里的汉字子集。

在仓库根目录运行，例如：

```powershell
python scripts/build/make_script_fonts.py
python scripts/build/build_banner.py
python scripts/build/build_toolbox.py
```

字体通过 Google Fonts 的 `text=` 接口按需子集化并内嵌进 SVG，首次运行需要联网；结果缓存在 `scripts/build/fonts/cache/`（已 gitignore）。预览图输出到 `scripts/build/preview/`（已 gitignore），需要本机安装 Chrome，可用环境变量 `CHROME` 指定路径。
