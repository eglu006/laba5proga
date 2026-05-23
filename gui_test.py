import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import os
import time
import ctypes
import sys

class PrintRedirector:
    def __init__(self, text_widget):
        self.text_widget = text_widget
    
    def write(self, text):
        if self.text_widget:
            self.text_widget.insert(tk.END, text)
            self.text_widget.see(tk.END)
    
    def flush(self):
        pass

import generate_csv2
import main_sort2

try:
    cpp_dll = ctypes.CDLL(os.path.abspath("sorter.dll"))
    cpp_dll.sort_file.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int]
    cpp_dll.sort_file.restype = None
    dll_loaded = True
    print("DLL загружена успешно")

except Exception as e:
    dll_loaded = False
    print(f"DLL не загружена: {e}")

def generate_thread():
    try:
        gen_btn.config(state="disabled")
        sort_btn.config(state="disabled")
        progress_bar.start()
        
        size_gb = size_var.get()
        status_label.config(text=f"Генерация файла {size_gb} ГБ...")
        
        generate_csv2.generate(size_gb)
        
        status_label.config(text="Генерация завершена!")
        progress_bar.stop()
        
        if os.path.exists('data.csv'):
            size = os.path.getsize('data.csv') / (1024**3)
            with open('data.csv', 'r', encoding='utf-8-sig') as f:
                rows = sum(1 for _ in f) - 1

            result_text.insert(tk.END, f"Имя: data.csv\n")
            result_text.insert(tk.END, f"Размер: {size:.2f} ГБ\n")
            result_text.insert(tk.END, f"Строк: {rows:,}\n\n")
        
        sort_btn.config(state="normal")
        
    except Exception as e:
        status_label.config(text=f"Ошибка: {e}")
        messagebox.showerror("Ошибка", str(e))
        progress_bar.stop()

    finally:
        gen_btn.config(state="normal")

def sort_thread():
    try:
        sort_btn.config(state="disabled")
        gen_btn.config(state="disabled")
        progress_bar.start()
        
        method = sort_method_var.get()
        column = column_var.get()
        order = order_var.get()
        key = column if order == "asc" else -column
        
        result_text.insert(tk.END, f"Сортировка ({method.upper()})\n")
        result_text.insert(tk.END, f"Столбец: {column}\n")
        result_text.insert(tk.END, f"Порядок: {order}\n")
        
        start_time = time.time()
        
        if method == "python":
            status_label.config(text="Сортировка Python...")
            output_file = "sorted.txt"
            rows = main_sort2.sort_all(key)
        else:
            if not dll_loaded:
                raise Exception("DLL не загружена")
            status_label.config(text="Сортировка C++...")
            output_file = "sorted.txt"
            cpp_dll.sort_file(b"data.csv", output_file.encode('utf-8'), key)

            with open(output_file, 'r', encoding='utf-8') as f:
                rows = sum(1 for _ in f) - 1
        
        tm = time.time() - start_time
        status_label.config(text=f"Сортировка завершена за {tm:.2f} сек")
        progress_bar.stop()
        
        result_text.insert(tk.END, f"\nРезультат:\n")
        result_text.insert(tk.END, f"Файл: {output_file}\n")
        result_text.insert(tk.END, f"Строк: {rows:,}\n")
        result_text.insert(tk.END, f"Время: {tm:.2f} сек\n\n")
        
        gen_btn.config(state="normal")
        
    except Exception as e:
        status_label.config(text=f"Ошибка: {e}")
        messagebox.showerror("Ошибка", str(e))
        progress_bar.stop()
    finally:
        sort_btn.config(state="normal")

def generate_file():
    try:
        if size_var.get() <= 0:
            error_label.config(text="Ошибка: размер файла должен быть больше 0")
            return
        error_label.config(text="")
        threading.Thread(target=generate_thread, daemon=True).start()
    except:
        error_label.config(text="Ошибка, введён символ")
        return

def sort_file():
    if not os.path.exists("data.csv"):
        messagebox.showerror("Ошибка", "Файл не сгенерирован")
        return
    threading.Thread(target=sort_thread, daemon=True).start()

def clear_output():
    result_text.delete(1.0, tk.END)

def show():
    output_file = "sorted.txt"
    
    try:
        start = int(st.get())
        end = int(ed.get())

        if start < 1:
            result_text.insert(tk.END, "Ошибка\n")
            return

        if end < start:
            result_text.insert(tk.END, "Ошибка\n")
            return

        result_text.delete(1.0, tk.END)
        result_text.insert(tk.END, f"Строки с {start} по {end}\n")
        
        ln_count = 0
        with open(output_file, 'r', encoding='utf-8-sig') as f:
            for i, line in enumerate(f):
                cur = i + 1
                if cur > end:
                    break
                if start <= cur <= end:
                    result_text.insert(tk.END, f"{cur:6d}: {line.rstrip()}\n")
                    ln_count += 1

        if ln_count == 0:
            result_text.insert(tk.END, f"Строк нет\n")

    except ValueError:
        result_text.insert(tk.END, "Ошибка: введите корректные числа\n")
    except Exception as e:
        result_text.insert(tk.END, f"Ошибка: {e}\n")

root = tk.Tk()
root.title("Сортировка")
root.geometry("800x800")

sys.stdout = PrintRedirector(None) 

main_frame = ttk.Frame(root, padding="10")
main_frame.pack(fill="both", expand=True)

range_frame = ttk.LabelFrame(main_frame, text="Просмотр строк", padding="10")
range_frame.grid(row=0, column=0, columnspan=3, sticky="ew", pady=5)


ttk.Label(range_frame, text="С какой:").pack(side="left", padx=5)
st = tk.StringVar(value="1")
start_entry = ttk.Entry(range_frame, textvariable=st, width=10)
start_entry.pack(side="left", padx=5)


ttk.Label(range_frame, text="По какую:").pack(side="left", padx=5)
ed = tk.StringVar(value="20")
end_entry = ttk.Entry(range_frame, textvariable=ed, width=10)
end_entry.pack(side="left", padx=5)


show_btn = ttk.Button(range_frame, text="Показать строки", command=show)
show_btn.pack(side="left", padx=10)

gen_frame = ttk.LabelFrame(main_frame, text="Генерация CSV файла", padding="10")
gen_frame.grid(row=1, column=0, columnspan=3, sticky="ew", pady=5) 

ttk.Label(gen_frame, text="Размер файла (ГБ):").pack(side="left", padx=5)
size_var = tk.DoubleVar(value=0.1)
ttk.Entry(gen_frame, textvariable=size_var, width=12).pack(side="left", padx=5)
ttk.Label(gen_frame, text="(0.01 - 1+ГБ)").pack(side="left", padx=5)

error_label = ttk.Label(gen_frame, text="")
error_label.pack(side="left", padx=10)

gen_btn = ttk.Button(gen_frame, text="Сгенерировать", command=generate_file)
gen_btn.pack(side="right", padx=10)

sort_frame = ttk.LabelFrame(main_frame, text="Сортировка", padding="10")
sort_frame.grid(row=2, column=0, columnspan=3, sticky="ew", pady=5) 

ttk.Label(sort_frame, text="Метод:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
sort_method_var = tk.StringVar(value="cpp")
ttk.Radiobutton(sort_frame, text="C++", variable=sort_method_var, value="cpp").grid(row=0, column=1, sticky="w")
ttk.Radiobutton(sort_frame, text="Python", variable=sort_method_var, value="python").grid(row=0, column=2, sticky="w")

ttk.Label(sort_frame, text="Столбец:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
column_var = tk.IntVar(value=1)
col_frame = ttk.Frame(sort_frame)
col_frame.grid(row=1, column=1, columnspan=2, sticky="w")
for i, name in enumerate(["1: id", "2: nameValute", "3: openData", "4: count", "5: closeData"]):
    ttk.Radiobutton(col_frame, text=name, variable=column_var, value=i+1).pack(side="left", padx=5)

ttk.Label(sort_frame, text="Порядок:").grid(row=2, column=0, sticky="w", padx=5, pady=5)
order_var = tk.StringVar(value="asc")
ttk.Radiobutton(sort_frame, text="По возрастанию", variable=order_var, value="asc").grid(row=2, column=1, sticky="w")
ttk.Radiobutton(sort_frame, text="По убыванию", variable=order_var, value="desc").grid(row=2, column=2, sticky="w")

btn_frame = ttk.Frame(sort_frame)
btn_frame.grid(row=3, column=0, columnspan=3, pady=10)

sort_btn = ttk.Button(btn_frame, text="Сортировать", command=sort_file)
sort_btn.pack(side="left", padx=5)

clear_btn = ttk.Button(btn_frame, text="Очистить вывод", command=clear_output)
clear_btn.pack(side="left", padx=5)

progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
progress_bar.grid(row=3, column=0, columnspan=3, sticky="ew", pady=5)

status_label = ttk.Label(main_frame, text="Готов к работе", font=("Arial", 10))
status_label.grid(row=4, column=0, columnspan=3, pady=5)

result_frame = ttk.LabelFrame(main_frame, text="Вывод", padding="5")
result_frame.grid(row=5, column=0, columnspan=3, sticky="nsew", pady=5)

result_text = scrolledtext.ScrolledText(result_frame, height=25, font=("Consolas", 9))
result_text.pack(fill="both", expand=True)

sys.stdout = PrintRedirector(result_text)

if not dll_loaded:
    result_text.insert(tk.END, "DLL не загружена\n")

main_frame.columnconfigure(0, weight=1)
main_frame.columnconfigure(1, weight=1)
main_frame.columnconfigure(2, weight=1)
main_frame.rowconfigure(5, weight=1)

sort_btn.config(state="disabled" if not os.path.exists('data.csv') else "normal")

root.mainloop()