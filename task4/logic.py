import tkinter as tk
import os
import sympy as sym
import subprocess
from tkinter import messagebox
clear_dir = 'datainfo3'
# RECOMPILE = True
RECOMPILE = False
SAVE_IMAGES_DIR = 'imagesdir2'


def get_otobrageniya():
    f = open('отображения.txt', 'r', encoding='utf-8')
    XY_funcs = {}
    count = 0
    by_names_count = {}
    for i, line in enumerate(f, start=1):
        line = line.strip()
        if not line: continue
        ind = line.find(':')
        left = line[:ind].strip()
        right = line[ind + 1:].strip()

        if left == "NAME":
            count += 1
            XY_funcs[right] = {}
            by_names_count[count] = right
        elif left in ["X", "Y"]:
            name = by_names_count[count]
            XY_funcs[name][left] = right.lower()
        elif left == "PARAMS":
            name = by_names_count[count]
            right = right.lower()
            if "," in right:
                params = right.split(",")
                for p in range(len(params)):
                    params[p] = params[p].strip()
            else:
                params = [right.strip()]
            XY_funcs[name][left] = params
        else:
            raise Exception(
                f"при считывании в файлике содержащем отобржаении ошибка при задании в строке {i}, левая часть была такой = {left}, right = {right}")

    return XY_funcs

class ScrollFrame():
    def __init__(self, master=None, **kwargs):
        self.master = master
        self.container = tk.Frame(master=self.master, **kwargs)
        # self.container.config(background='green')
        self.canvas = tk.Canvas(self.container)
        # self.canvas.config(background='red')
        self.scrollbar = tk.Scrollbar(self.container, orient="vertical", command=self.canvas.yview)
        # contents of the scrollable frame change
        self.scrollable_frame = tk.Frame(self.canvas)
        # self.scrollable_frame.config(background='blue')


        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )
        interior_id = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)
        # on the future
        # container
        # canvas
        # not use scrollable_frame
        self.container.bind('<Enter>', self._bound_to_mousewheel)
        self.container.bind('<Leave>', self._unbound_to_mousewheel)

        # todo: track changes to the canvas and frame width and sync. update scrollbar
        # todo: append with sync  elements in scrollable_frame
        def _configure_interior(event):
            # Update the scrollbars to match the size of the inner frame.
            interior = self.scrollable_frame
            canvas = self.canvas
            size = (interior.winfo_reqwidth(), interior.winfo_reqheight())
            canvas.config(scrollregion="0 0 %s %s" % size)
            if interior.winfo_reqwidth() != canvas.winfo_width():
                # Update the canvas's width to fit the inner frame.
                canvas.config(width=interior.winfo_reqwidth())

        self.scrollable_frame.bind('<Configure>', _configure_interior)

        def _configure_canvas(event):
            interior = self.scrollable_frame
            canvas = self.canvas
            if interior.winfo_reqwidth() != canvas.winfo_width():
                # Update the inner frame's width to fill the canvas.
                canvas.itemconfigure(interior_id, width=canvas.winfo_width())

        self.canvas.bind('<Configure>', _configure_canvas)


    def _bound_to_mousewheel(self, event):
        # print('in scroll canvas enter')
        self.container.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbound_to_mousewheel(self, event):
        self.container.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def pack(self, **kwargs):
        self.container.pack(**kwargs)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
    def grid(self, **kwargs):
        for i in range(1): self.container.rowconfigure(index=i, weight=1, minsize=20)
        for i in range(2): self.container.columnconfigure(index=i, weight=1, minsize=20)
        self.canvas.grid(row=0, column=0, padx=5, pady=5, ipadx=5, ipady=5, sticky='nsew')
        self.scrollbar.grid(row=0, column=1, sticky='ns')

        self.container.grid(**kwargs)
    def place(self, **kwargs):
        self.container.place(**kwargs)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")


def create_dll(formula_x, formula_y, params_kwargs):
    global clear_dir
    # Преобразование формул в выражения sympy
    j_x_expr = sym.sympify(formula_x).subs(params_kwargs)
    j_y_expr = sym.sympify(formula_y).subs(params_kwargs)

    # Генерация C++ кода для j_x и j_y
    j_x_cpp = sym.cxxcode(j_x_expr, assign_to='j_x_value')
    j_y_cpp = sym.cxxcode(j_y_expr, assign_to='j_y_value')

    print(j_x_cpp)
    print(j_y_cpp)

    # Формирование C++ кода для DLL
    cpp_code = f"""#include <iostream>
    #include <cmath>

    // export func j_y
    extern "C" __declspec(dllexport) double j_x(double x, double y) {{
        double {j_x_cpp}
        return j_x_value;
    }}

    // export func j_y
    extern "C" __declspec(dllexport) double j_y(double x, double y) {{
        double {j_y_cpp}
        return j_y_value;
    }}
    """

    print("C++ файл 'my_library.cpp' был успешно создан.")

    # Запись C++ кода в файл
    with open("my_library.cpp", "w") as file:
        file.write(cpp_code)

    # Запуск процесса с передачей аргументов
    if not os.path.exists('my_library.cpp'):
        raise FileExistsError('my_library.cpp')

    process = subprocess.Popen(
        'g++ -O3 -shared -funroll-loops -ftree-vectorize -Os -march=native -mtune=native -o my_library.dll my_library.cpp'.split(),
        stdout=subprocess.PIPE,  # Перехват stdout
        stderr=subprocess.PIPE,  # Перехват stderr
        text=True  # Чтобы вывод был в виде строк (не байтов)
    )

    # async code
    os.makedirs(clear_dir, exist_ok=True)
    for filename in os.listdir(clear_dir):
        file_path = os.path.join(clear_dir, filename)
        os.remove(file_path)

    status = 0
    # Получаем вывод процесса
    stdout_data, stderr_data = process.communicate()

    # Декодируем и выводим результаты
    returned = process.returncode
    print('ret', returned)
    print('stdout:', stdout_data)
    print('stderr:', stderr_data)

    status = returned
    if status != 0:
        messagebox.showerror(title="g++ compiling errors",
                             message="не получилось скомпилировать с++ используя mingw")
        return
    else:
        print('-- successful compile c++')
        print("C++ файл 'my_library.dll' был успешно создан (перескомпилиирован для данного отображения).")

    if not os.path.exists('my_library.dll'):
        messagebox.showerror(title="g++ compiling errors",
                             message="не получилось скомпилировать с++ используя mingw и при этом вернуло ненулевой статус (успешное выполнение)")
        return

    return



