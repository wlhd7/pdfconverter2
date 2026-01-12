## 项目目标
- 使用 tkinter 实现图形界面工具：选择单个 PDF 或目录，递归查找并按用户指定页码范围（例如 `1`, `2`, `2-5`, `全部`）将 PDF 转为 PNG，输出到指定目录并保留原目录结构。

## 概览 / 原理
1. 界面（`main.py`）收集输入：源（文件或目录）、输出目录、页码范围。
2. 递归遍历源目录收集 PDF 文件（若选择单个文件则仅处理该文件）。
3. 使用 PyMuPDF 将指定页码渲染为 PNG 并写入输出目录，保持原始相对路径。
4. 用户输入保存到主目录的 `.pdfconverter_config.json`，下次启动自动加载。

## 主要文件与职责
- `main.py`：程序入口，界面与主流程。
- `pdf_utils.py`（若存在）：PDF 打开、页码解析、渲染与保存逻辑。
- `config.py`（若存在）：配置读写（`.pdfconverter_config.json`）。

## 配置文件说明
配置保存路径：用户主目录下的 `.pdfconverter_config.json`。字段示例：
```json
{
  "source_path": "C:/path/to/file_or_folder.pdf",
  "output_path": "C:/path/to/output_folder",
  "page_range": "1,2,2-5"
}
```

## 界面交互要点
- 界面包含两个选择按钮：一个用于选择单个 PDF 文件（文件对话框），另一个用于选择目录（目录对话框）。
- 其他输入：输出目录选择、页码范围文本框、开始转换按钮。
- 所有输入在成功执行转换后保存到 `.pdfconverter_config.json` 以便下次预填充。

## 目录映射行为
输出目录下会按源文件的相对路径创建子目录，例如：
```
源: C:/docs/2025/report.pdf
输出根: D:/images
结果: D:/images/docs/2025/report_page_1.png
```

## 异常处理与日志
- 建议关键操作（文件打开、渲染、写入）加异常捕获。默认行为：弹窗提示用户错误；项目可扩展日志记录（文件或控制台）。

## 依赖与版本
- Python 标准库：`tkinter`（UI）。
- 第三方：`PyMuPDF`（建议 1.22.0+）。
安装示例：
```bash
pip install PyMuPDF
```

## 运行与打包
- 运行（开发/调试）：
```bash
python main.py
```
- 打包为 Windows 可执行文件（可选）：
```bash
pip install pyinstaller
pyinstaller --noconsole --onefile main.py
```

## 测试与调试建议
- 本项目无专用测试脚本；推荐在含 2-3 个样例 PDF 的测试目录上运行 `main.py` 并观察输出结构。
- 若遇渲染异常，尝试使用 PyMuPDF 在交互式环境打开并渲染单页以复现问题。

## 常见问题与解决办法
- 转换失败：常见于加密 PDF、损坏文件或页码超出范围 — 在界面层面先做页码边界校验并提示用户。
- 图片未写入：检查输出目录权限与磁盘空间，确保程序有写权限。

## 贡献与风格
- 命名风格：小写 + 下划线（例如 `convert_pdf_to_png`）。
- 保持函数职责单一；将 UI 与处理逻辑分离便于测试。
- 提交重要改动时在本文件追加说明。

----
请确认是否需要我把说明再压缩为更短的快速参考（20-30 行），或者把每一节对应到具体文件行号。