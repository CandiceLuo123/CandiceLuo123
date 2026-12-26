# scripts/build

生成 `assets/` 里所有装饰 SVG 的脚本（hero、now、书架、胶囊按钮、印章）。

| 脚本 | 产物 |
| --- | --- |
| `build_hero.py` | `assets/hero-light.svg`、`assets/hero-dark.svg` |
| `build_now.py` | `assets/now-light.svg`、`assets/now-dark.svg` |
| `build_shelf.py` | `assets/works-shelf.svg` |
| `build_ui.py` | `assets/btn-blog.svg`、`btn-works.svg`、`btn-writing.svg`、`btn-mail.svg`、`seal.svg` |
| `preview_stats.py` | 预览 `assets/stats-{light,dark}.svg`（统计卡本体由 `scripts/update_stats.py` 更新） |
| `make_script_fonts.py` | 重新生成 `scripts/fonts/` 的字体子集（仅当统计卡文案改动时需要） |
| `svgkit.py` | 公共工具：字体子集、Chrome 截图预览 |

在仓库根目录运行，例如：

```powershell
python scripts/build/build_hero.py
python scripts/build/build_now.py
python scripts/build/build_shelf.py
python scripts/build/build_ui.py
```

字体通过 Google Fonts 的 `text=` 接口按需子集化并内嵌进 SVG，首次运行需要联网；结果缓存在 `scripts/build/fonts/cache/`（已 gitignore）。预览图输出到 `scripts/build/preview/`（已 gitignore），需要本机安装 Chrome，可用环境变量 `CHROME` 指定路径。
