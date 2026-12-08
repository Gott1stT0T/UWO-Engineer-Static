# ES1022Y · Engineering Statics 学习网站

按 2026 Fall 讲义顺序整理的工程静力学学习网站，覆盖 **20 讲 / 5 个学习单元**，并保留 **367 张原始课件裁切图**。

## 打开方式

直接用浏览器打开 `index.html` 即可。课件图片在 `assets/slides/` 中，使用相对路径，所以请保持整个文件夹结构不变。

如果浏览器对本地文件的脚本有限制，可以在本目录启动任意静态服务器，例如：

```bash
python -m http.server 8000
```

然后访问 `http://localhost:8000/`。

## 页面功能

- **左侧可收起目录**：5 个单元、20 讲；单元可逐个展开 / 收起，顶部按钮收起整个目录，移动端为抽屉。
- **右侧快速跳转**：全部章节列表，以及当前讲的“本讲小节”；滚动时自动高亮。窄屏时折叠为右下角“跳转”按钮。
- **夜间模式**：顶栏切换，跟随系统初始偏好，并记忆选择。
- **全文目录搜索**：按 `/` 聚焦，可搜英文术语（如 `spring`、`moment`）或中文概念。
- **原始课件**：每讲页脚打开该讲的完整讲义图片，支持缩略图、上一张 / 下一张和键盘方向键。
- **公式速查**：页面末尾汇总全部核心公式；顶栏“公式”按钮可随时跳转。
- **打印样式**：直接打印 / 导出 PDF 时自动隐藏导航，保留正文与图。

## 目录结构

```text
es1022y-guide/
├── index.html                 # 生成后的完整网站（正文 + CSS + JS 内联）
├── course.py                  # 课程单元 / 讲次元数据
├── build.py                   # 静态生成脚本
├── src/
│   ├── unit-1.html … unit-5.html   # 20 讲正文
│   ├── formulas.html          # 公式速查
│   ├── style.css              # 视觉系统与响应式
│   └── app.js                 # 目录、滚动监听、搜索、夜间模式、课件灯箱
├── assets/
│   ├── slides/                # 367 张 WebP 课件图
│   └── slides-manifest.json   # 每讲的图片数量
└── tools/
    └── extract_slides.py      # 从 2-up PDF 裁切课件的脚本
```

## 重新生成

站点是纯静态的，没有运行时依赖。修改 `src/` 或 `course.py` 后运行：

```bash
python build.py
```

如果要从原始 PDF 重新裁切课件，需要 Python 3、PyMuPDF 与 Pillow，然后运行 `python tools/extract_slides.py`（脚本内的 PDF 路径按本机 Downloads 目录设置）。

## 说明

- 内容根据 ES1022Y 2026 Fall 讲义与 Hibbeler *Engineering Mechanics: Statics* (15th ed.) 整理，供学习复习使用，不是 Western University 官方材料。
- 行政细节、评分比例与考试安排以 OWL / 最新 course outline 为准。
