# scripts/build

生成 `assets/` 里静态装饰 SVG 的脚本（banner 主视觉）。

| 脚本 | 产物 |
| --- | --- |
| `build_banner.py` | `assets/banner-light.svg`、`assets/banner-dark.svg` |
| `make_script_fonts.py` | 重新生成 `scripts/fonts/` 的字体子集（banner 与统计卡文案改动时需要） |
| `svgkit.py` | 公共工具：字体子集、Chrome 截图预览 |

统计卡 `assets/stats-{light,dark}.svg` 由根目录的 `scripts/update_stats.py` 生成并每周自动刷新，不在这里维护。

在仓库根目录运行，例如：

```powershell
python scripts/build/make_script_fonts.py
python scripts/build/build_banner.py
```

字体通过 Google Fonts 的 `text=` 接口按需子集化并内嵌进 SVG，首次运行需要联网；结果缓存在 `scripts/build/fonts/cache/`（已 gitignore）。预览图输出到 `scripts/build/preview/`（已 gitignore），需要本机安装 Chrome，可用环境变量 `CHROME` 指定路径。