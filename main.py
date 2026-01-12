import os
import json
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

try:
    import fitz  # PyMuPDF
except Exception as e:
    fitz = None

from config import load_config, save_config
from pdf_utils import collect_pdfs, parse_page_range, convert_pdf_to_images

CONFIG_PATH = os.path.join(Path.home(), '.pdfconverter_config.json')


class PDFConverterApp:
    def __init__(self, root):
        self.root = root
        root.title('PDF → PNG Converter')

        cfg = load_config(CONFIG_PATH)

        # Source selection
        frm = tk.Frame(root)
        frm.pack(padx=8, pady=6, fill='x')

        tk.Label(frm, text='源（文件或目录）：').grid(row=0, column=0, sticky='w')
        self.source_var = tk.StringVar(value=cfg.get('source_path', ''))
        self.source_entry = tk.Entry(frm, textvariable=self.source_var, width=60)
        self.source_entry.grid(row=1, column=0, columnspan=3, sticky='w')
        tk.Button(frm, text='选择文件', command=self.select_file).grid(row=1, column=3, padx=4)
        tk.Button(frm, text='选择目录', command=self.select_folder).grid(row=1, column=4)

        # Output directory
        tk.Label(frm, text='输出目录：').grid(row=2, column=0, sticky='w', pady=(8, 0))
        self.output_var = tk.StringVar(value=cfg.get('output_path', ''))
        self.output_entry = tk.Entry(frm, textvariable=self.output_var, width=60)
        self.output_entry.grid(row=3, column=0, columnspan=3, sticky='w')
        tk.Button(frm, text='选择输出目录', command=self.select_output).grid(row=3, column=3, padx=4)
        
        # Page range
        tk.Label(frm, text='页码范围（例如 1,2-5 或 全部）：').grid(row=4, column=0, sticky='w', pady=(8, 0))
        self.pages_var = tk.StringVar(value=cfg.get('page_range', '全部'))
        self.pages_entry = tk.Entry(frm, textvariable=self.pages_var, width=30)
        self.pages_entry.grid(row=5, column=0, sticky='w')

        # Start button and status
        btn_frm = tk.Frame(root)
        btn_frm.pack(padx=8, pady=8, fill='x')
        self.start_btn = tk.Button(btn_frm, text='转换并下载', command=self.start_conversion)
        self.start_btn.pack(side='left')

        self.status_var = tk.StringVar(value='就绪')
        tk.Label(btn_frm, textvariable=self.status_var).pack(side='left', padx=12)

        # Save config on close
        root.protocol('WM_DELETE_WINDOW', self.on_close)

    def select_file(self):
        p = filedialog.askopenfilename(filetypes=[('PDF files', '*.pdf'), ('All files', '*.*')])
        if p:
            self.source_var.set(p)

    def select_folder(self):
        p = filedialog.askdirectory()
        if p:
            self.source_var.set(p)

    def select_output(self):
        p = filedialog.askdirectory()
        if p:
            self.output_var.set(p)

    def start_conversion(self):
        src = self.source_var.get().strip()
        out = self.output_var.get().strip()
        pages_text = self.pages_var.get().strip() or '全部'

        if not src:
            messagebox.showwarning('Missing input', 'Please choose a source file or folder.')
            return
        if not out:
            messagebox.showwarning('Missing output', 'Please choose an output directory.')
            return
        if fitz is None:
            messagebox.showerror('Missing dependency', 'PyMuPDF not installed. Run: pip install PyMuPDF')
            return

        # Save config
        save_config(CONFIG_PATH, {
            'source_path': src,
            'output_path': out,
            'page_range': pages_text,
        })

        # Run conversion in background
        t = threading.Thread(target=self._run_conversion, args=(src, out, pages_text), daemon=True)
        t.start()
        self.start_btn.config(state='disabled')
        self.status_var.set('转换中...')

    def _run_conversion(self, src, out, pages_text):
        try:
            pdfs = collect_pdfs(src)
            if not pdfs:
                raise RuntimeError('No PDF files found in source')

            page_selector = parse_page_range(pages_text)

            total = 0
            for pdf in pdfs:
                # Determine source root to preserve relative path.
                if os.path.isdir(src):
                    src_root = os.path.abspath(src)
                else:
                    src_root = os.path.dirname(os.path.abspath(src))

                converted = convert_pdf_to_images(pdf, src_root, out, page_selector)
                total += converted

            self.status_var.set(f'完成 — 共创建 {total} 张图片')
            messagebox.showinfo('完成', f'转换完成。共创建 {total} 张图片。')
        except Exception as e:
            messagebox.showerror('Error', str(e))
            self.status_var.set('Error')
        finally:
            self.start_btn.config(state='normal')

    def on_close(self):
        # Save current entries
        save_config(CONFIG_PATH, {
            'source_path': self.source_var.get().strip(),
            'output_path': self.output_var.get().strip(),
            'page_range': self.pages_var.get().strip() or '全部',
        })
        self.root.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    app = PDFConverterApp(root)
    root.mainloop()
