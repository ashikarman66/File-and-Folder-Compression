import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
from pathlib import Path
import archive


class ModernCompressorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Huffman Compressor Pro - Lossless")
        self.root.geometry("700x520")
        self.root.resizable(True, True)
        self.root.configure(bg='#f0f0f0')

        self.setup_styles()

        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.mode = tk.StringVar(value="compress")

        self.create_widgets()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TFrame', background='#f0f0f0')
        style.configure('TLabel', background='#f0f0f0', font=('Segoe UI', 10))
        style.configure('TLabelframe', background='#f0f0f0', font=('Segoe UI', 10, 'bold'))
        style.configure('TLabelframe.Label', background='#f0f0f0', font=('Segoe UI', 10, 'bold'))
        style.configure('TButton', font=('Segoe UI', 10), padding=6)
        style.configure('TEntry', font=('Segoe UI', 10), padding=4)
        style.configure('TProgressbar', thickness=12)

    def create_widgets(self):
        header = tk.Frame(self.root, bg='#2c7da0', height=60)
        header.pack(fill='x')
        tk.Label(header, text="📦 Huffman File & Folder Compressor",
                 font=('Segoe UI', 16, 'bold'), fg='white', bg='#2c7da0').pack(pady=15)

        main = ttk.Frame(self.root, padding="15")
        main.pack(fill='both', expand=True)

        mode_frame = ttk.LabelFrame(main, text="Operation Mode", padding="10")
        mode_frame.pack(fill='x', pady=(0, 10))
        ttk.Radiobutton(mode_frame, text="Compress (File or Folder → ZIP)", variable=self.mode,
                        value="compress", command=self.update_ui).pack(anchor='w')
        ttk.Radiobutton(mode_frame, text="Decompress (ZIP → Restore Original Files)", variable=self.mode,
                        value="decompress", command=self.update_ui).pack(anchor='w', pady=(5, 0))

        input_frame = ttk.LabelFrame(main, text="Input", padding="10")
        input_frame.pack(fill='x', pady=(0, 10))
        entry_input = ttk.Entry(input_frame, textvariable=self.input_path, width=55)
        entry_input.pack(side='left', padx=(0, 5), fill='x', expand=True)
        ttk.Button(input_frame, text="Browse", command=self.browse_input).pack(side='left')

        output_frame = ttk.LabelFrame(main, text="Output", padding="10")
        output_frame.pack(fill='x', pady=(0, 10))
        entry_output = ttk.Entry(output_frame, textvariable=self.output_path, width=55)
        entry_output.pack(side='left', padx=(0, 5), fill='x', expand=True)
        ttk.Button(output_frame, text="Browse", command=self.browse_output).pack(side='left')

        progress_frame = ttk.LabelFrame(main, text="Progress", padding="10")
        progress_frame.pack(fill='x', pady=(0, 10))
        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate')
        self.progress_bar.pack(fill='x')
        self.progress_label = ttk.Label(progress_frame, text="Ready", anchor='center')
        self.progress_label.pack(pady=(5, 0))

        self.action_btn = tk.Button(main, text="Compress to ZIP", command=self.start_operation,
                                    bg='#2c7da0', fg='white', font=('Segoe UI', 12, 'bold'),
                                    relief='flat', padx=20, pady=8, cursor='hand2')
        self.action_btn.pack(pady=15)

        self.status_bar = tk.Label(self.root, text="✅ Ready", bd=1, relief='sunken', anchor='w',
                                   bg='#e0e0e0', font=('Segoe UI', 9))
        self.status_bar.pack(side='bottom', fill='x')

    def update_ui(self):
        if self.mode.get() == "compress":
            self.action_btn.config(text="Compress to ZIP", bg='#2c7da0')
            self.status_bar.config(text="Select a file or folder to compress. Output will be a ZIP archive.")
        else:
            self.action_btn.config(text="Decompress ZIP", bg='#2c7da0')
            self.status_bar.config(text="Select a ZIP file created by this tool. Files will be restored.")

    def browse_input(self):
        if self.mode.get() == "compress":
            self.show_file_folder_dialog()
        else:
            path = filedialog.askopenfilename(title="Select ZIP file to decompress",
                                              filetypes=[("ZIP files", "*.zip")])
            if path:
                self.input_path.set(path)
                output_dir = Path(path).parent / (Path(path).stem + "_extracted")
                self.output_path.set(str(output_dir))

    def show_file_folder_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Select Input Type")
        dialog.geometry("300x150")
        dialog.resizable(False, False)
        dialog.configure(bg='#f0f0f0')
        dialog.transient(self.root)
        dialog.grab_set()

        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (300 // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (150 // 2)
        dialog.geometry(f"+{x}+{y}")

        label = tk.Label(dialog, text="What do you want to compress?",
                         font=('Segoe UI', 11), bg='#f0f0f0', pady=10)
        label.pack()

        button_frame = tk.Frame(dialog, bg='#f0f0f0')
        button_frame.pack(pady=20)

        def select_file():
            path = filedialog.askopenfilename(title="Select file to compress")
            if path:
                self.input_path.set(path)
                base = Path(path)
                output = base.parent / (base.name + ".zip")
                self.output_path.set(str(output))
            dialog.destroy()

        def select_folder():
            path = filedialog.askdirectory(title="Select folder to compress")
            if path:
                self.input_path.set(path)
                base = Path(path)
                output = base.parent / (base.name + ".zip")
                self.output_path.set(str(output))
            dialog.destroy()

        btn_file = tk.Button(button_frame, text="📄 File", command=select_file,
                             bg='#2c7da0', fg='white', font=('Segoe UI', 10, 'bold'),
                             relief='flat', padx=20, pady=5, cursor='hand2')
        btn_file.pack(side='left', padx=10)

        btn_folder = tk.Button(button_frame, text="📁 Folder", command=select_folder,
                               bg='#2c7da0', fg='white', font=('Segoe UI', 10, 'bold'),
                               relief='flat', padx=20, pady=5, cursor='hand2')
        btn_folder.pack(side='left', padx=10)

    def browse_output(self):
        if self.mode.get() == "compress":
            path = filedialog.asksaveasfilename(defaultextension=".zip",
                                                filetypes=[("ZIP Archive", "*.zip")])
            if path:
                self.output_path.set(path)
        else:
            path = filedialog.askdirectory(title="Select output folder for decompressed files")
            if path:
                self.output_path.set(path)

    def start_operation(self):
        if not self.input_path.get():
            messagebox.showerror("Error", "Please select an input file/folder")
            return
        if not self.output_path.get():
            messagebox.showerror("Error", "Please specify output path")
            return

        self.action_btn.config(state='disabled', bg='#a0a0a0')
        self.progress_bar.config(mode='indeterminate')
        self.progress_bar.start(10)
        self.progress_label.config(text="Processing...")

        thread = threading.Thread(target=self.run_operation)
        thread.daemon = True
        thread.start()

    def run_operation(self):
        try:
            if self.mode.get() == "compress":
                self.compress()
            else:
                self.decompress()
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
        finally:
            self.root.after(0, self.operation_finished)

    def compress(self):
        src = self.input_path.get()
        dst = self.output_path.get()
        if not dst.lower().endswith('.zip'):
            dst += '.zip'

        def progress_callback(current, total, filename):
            self.root.after(0, lambda: self.progress_label.config(
                text=f"Compressing ({current}/{total}): {os.path.basename(filename)}"))

        archive.compress_to_zip(src, dst, progress_callback)

        if Path(src).is_file():
            original_size = Path(src).stat().st_size
        else:
            original_size = sum(f.stat().st_size for f in Path(src).rglob('*') if f.is_file())
        zip_size = os.path.getsize(dst)
        ratio = (1 - zip_size / original_size) * 100 if original_size > 0 else 0

        if ratio <= 0:
            msg = (f"Compression finished, but file size could NOT be reduced.\n\n"
                   f"Original size: {original_size:,} bytes\n"
                   f"ZIP size: {zip_size:,} bytes\n\n"
                   f"⚠️ This happens because the input is already compressed (e.g., PDF, JPG, MP4, ZIP).\n"
                   f"Huffman (lossless) cannot shrink it further.\n\n"
                   f"The ZIP contains the original data stored without change.\n"
                   f"Decompression will restore the exact original file.\n\n"
                   f"To see compression in action, test with a large TEXT file.")
        else:
            msg = (f"Compression successful! Size reduced.\n\n"
                   f"Original size: {original_size:,} bytes\n"
                   f"ZIP size: {zip_size:,} bytes\n"
                   f"Savings: {ratio:.1f}%\n\n"
                   f"ZIP saved at:\n{dst}\n\n"
                   f"✅ Lossless – decompression restores every byte exactly.")

        self.root.after(0, lambda: messagebox.showinfo("Compression Result", msg))
        self.root.after(0, lambda: self.status_bar.config(text=f"Saved to {dst}"))

    def decompress(self):
        zip_path = self.input_path.get()
        out_dir = self.output_path.get()

        def progress_callback(current, total, filename):
            self.root.after(0, lambda: self.progress_label.config(
                text=f"Decompressing ({current}/{total}): {filename}"))

        archive.decompress_zip(zip_path, out_dir, progress_callback)

        self.root.after(0, lambda: messagebox.showinfo("Success",
                                                       f"Decompression completed!\n\n"
                                                       f"Files restored to:\n{out_dir}\n\n"
                                                       f"✅ All original files recovered exactly (same size, same content)."))
        self.root.after(0, lambda: self.status_bar.config(text=f"Restored to {out_dir}"))

    def operation_finished(self):
        self.progress_bar.stop()
        self.progress_bar.config(mode='indeterminate')
        self.progress_label.config(text="Done")
        self.action_btn.config(state='normal', bg='#2c7da0')


def main():
    root = tk.Tk()
    app = ModernCompressorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()