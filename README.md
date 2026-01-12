PDF → PNG Converter (tkinter + PyMuPDF)

Quick start

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Run the app (Windows 10 recommended):

```bash
python main.py
```

UI notes

- Two source buttons: `Select File` and `Select Folder`.
- Choose output folder and enter page range (e.g. `1,2,2-5` or `全部`).
- Config is saved to `~/.pdfconverter_config.json`.

Files

- `main.py` — UI and main flow.
- `pdf_utils.py` — PDF discovery and conversion helpers.
- `config.py` — load/save configuration.

Packaging

Use `pyinstaller --noconsole --onefile main.py` to build a Windows exe.
