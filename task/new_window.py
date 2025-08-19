import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import networkx.algorithms as algo
import matplotlib.patches as mpatches  # legend creator
from tqdm import trange
import os, shutil
from math import ceil
import sympy as sym
import time
from tqdm import trange
import subprocess
import gc
from tkinter import messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import os.path
import networkx as nx
import numpy as np
import matplotlib.pyplot as plt
import time
from PIL import Image, ImageOps
import gc
from tqdm import trange, tqdm
import glob
from PIL import Image, ImageDraw, ImageFont, ImageOps
from math import ceil
import re
from mayavi import mlab
from functools import partial

import tkinter as tk
import tkinter.ttk as ttk
from tkinter import scrolledtext
from logic import *
import sympy as sym
import time
from matplotlib import cm
from matplotlib.colors import Normalize
from logic import *

X, Y, x, y, Z, z = sym.symbols('X Y x y Z z', real=True)
readonlybackground_color = 'gray85'
symbols_dict = locals()
symbols_dict = {key: symbols_dict[key] for key in ['X', 'Y', 'x', 'y', 'Z', 'z']}
otobrageniya_dict = get_otobrageniya()

root_main = tk.Tk()
root_main.config(bg="#FFFFFF")
root_main.geometry("1600x600+100+100")
root_main.title("Поиск экстремальных циклов и спектра усреднения")  # ... функции оснащения

FONT_FOR_PARAMS = ('system', 25, 'bold')
params = []
param_index = 0

os.makedirs(clear_dir, exist_ok=True)
for filename in os.listdir(clear_dir):
    file_path = os.path.join(clear_dir, filename)
    os.remove(file_path)

root_ = ScrollFrame(master=root_main)
root_.pack(expand=True, fill='both')
root = root_.scrollable_frame

frame_with_input = tk.Frame(root)
frame_with_input.pack(fill='x', side=tk.TOP, expand=True)

frame_with_params = tk.Frame(root)
frame_with_params.pack(anchor='nw', side=tk.TOP, fill='x', expand=True)

FONT_FOR_INPUT = ('system', 25, 'bold')
tk.Label(frame_with_input, text='отображение по X', justify='center', font=FONT_FOR_INPUT).grid(row=0, sticky='nsew')
tk.Label(frame_with_input, text='отображение по Y', justify='center', font=FONT_FOR_INPUT).grid(row=2, sticky='nsew')
tk.Label(frame_with_input, text='функция оснащения', justify='center', font=FONT_FOR_INPUT).grid(row=4, sticky='nsew')

entry_X = tk.Entry(frame_with_input, justify='left', font=FONT_FOR_INPUT, relief='groove', borderwidth=5)
entry_X.grid(row=1, sticky='nsew', pady=(5, 5))
entry_Y = tk.Entry(frame_with_input, justify='left', font=FONT_FOR_INPUT, relief='groove', borderwidth=5)
entry_Y.grid(row=3, sticky='nsew', pady=(5, 5))
entry_OSN = tk.Entry(frame_with_input, justify='left', font=FONT_FOR_INPUT, relief='groove', borderwidth=5)
entry_OSN.grid(row=5, sticky='nsew', pady=(5, 5))

tk.Label(frame_with_input, text='Параметры', justify=tk.CENTER, font=FONT_FOR_INPUT).grid(row=6, sticky='nsew')
for i in range(7):
    frame_with_input.rowconfigure(index=i, weight=1)
for j in range(1):
    frame_with_input.columnconfigure(index=j, weight=1)

frame_with_hyperparams = tk.Frame(frame_with_params)
frame_with_hyperparams.pack(fill='x', expand=True, anchor='nw', side=tk.TOP)


def is_valid(newval, entry):
    entry = root.nametowidget(entry)
    ind = entry.get().find('=')

    if ind == -1:
        return False  # Ensure there is an "=" in the text

    left_part = entry.get()[:ind + 1]
    right_part = newval[ind + 1:]

    # Prevent changes to the left part
    if not newval.startswith(left_part):
        return False

    # Allow only numbers (including negative numbers and decimals) in the right part
    if re.match(r"^ *-?\d*\.?\d*$", right_part.rstrip()):
        return True
    return False


check = (root.register(is_valid), "%P", "%W")  # %W - имя виджета

FONT_FOR_HYPERPARAMS = ('system', 12)
entry_Kx = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_Kx.insert(0, 'Количество ячеек по X, Y = 1')
entry_Kx.config(validate="key", validatecommand=check, state="readonly")
entry_Kx.grid(row=0, column=0, sticky='we', columnspan=2)

entry_Sx = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_Sx.insert(0, 'Количество скан точек по X, Y = ')
entry_Sx.config(validate="key", validatecommand=check)
entry_Sx.grid(row=1, column=0, sticky='we', columnspan=2)

entry_xmin = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_xmin.insert(0, 'x_min = ')
entry_xmin.config(validate="key", validatecommand=check)
entry_xmin.grid(row=2, column=0, sticky='we')

entry_xmax = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_xmax.insert(0, 'x_max = ')
entry_xmax.config(validate="key", validatecommand=check)
entry_xmax.grid(row=2, column=1, sticky='we')

entry_ymin = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_ymin.insert(0, 'y_min = ')
entry_ymin.config(validate="key", validatecommand=check)
entry_ymin.grid(row=3, column=0, sticky='we')

entry_ymax = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_ymax.insert(0, 'y_max = ')
entry_ymax.config(validate="key", validatecommand=check)
entry_ymax.grid(row=3, column=1, sticky='we')

entry_SxFactor = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_SxFactor.insert(0, 'Новых ячеек по X, Y = 2')
entry_SxFactor.config(validate="key", validatecommand=check)  # , state="readonly"
entry_SxFactor.grid(row=4, column=0, columnspan=2, sticky='we')

entry_iter = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_iter.insert(0, 'Количество итераций для приближения ЦРМ = ')
entry_iter.config(validate="key", validatecommand=check)
entry_iter.grid(row=5, column=0, columnspan=2, sticky='we')

# Настройка растяжения для колонок

for i in range(2):
    frame_with_hyperparams.grid_columnconfigure(i, weight=1)

frame_with_params_info = tk.Frame(frame_with_params)
frame_with_params_info.pack(anchor='nw', side=tk.TOP, fill='x', expand=True)


def add_param():
    global param_index, params
    params.append(
        tk.Entry(frame_with_params_info, justify='left', state=tk.NORMAL, font=FONT_FOR_PARAMS)
    )
    param_index += 1
    params[-1].grid(row=param_index, column=0, columnspan=2, sticky='we')
    params[-1].focus()


def del_param():
    global param_index, params
    if param_index > 0:
        params[-1].grid_forget()
        params.pop(-1)
        param_index -= 1


def clear_entry(entry, state=False):
    if isinstance(entry, str):
        entry = root.nametowidget(entry)
    if state:
        entry.config(state=tk.NORMAL)
    e = entry.get()
    ind = e.find('=')
    entry.delete(ind + 2, 'end')
    if state:
        entry.config(state=tk.DISABLED)


def get_str_from_entry(entry):
    e = entry.get()
    ind = e.find('=')
    input_value = e[ind + 1:].strip()
    return input_value


def get_entry(entry, state=False):
    # if isinstance(entry, str):
    #     entry = root.nametowidget(entry)

    if state:
        entry.config(state=tk.NORMAL)
    e = entry.get()
    ind = e.find('=')
    input_value = e[ind + 1:].strip()

    if '.' in input_value:
        numeric_value = float(input_value)  # Преобразуем в float
    else:
        numeric_value = int(input_value)  # Преобразуем в int
    if state:
        entry.config(state=tk.DISABLED)
    return numeric_value
    # return eval(e[ind+1].strip())


def insert_entry(entry, value, state=False):
    if state:
        entry.config(state=tk.NORMAL)
    e = entry.get()
    ind = e.find('=')
    entry.insert(ind + 2, str(value))
    if state:
        entry.config(state=tk.DISABLED)


def parametrs_parse():
    global params, params_kwargs, symbols_dict
    params_kwargs = {}
    # params: list[tk.Entry]
    print('параметры считаны')
    for p_entry in params:

        p_text = p_entry.get().strip()
        # Используем регулярное выражение для извлечения имени и значения
        match = re.match(r'^\s*(\w+)\s*=\s*([-+]?\d*\.?\d+)\s*$', p_text)

        if not match:
            print(match, p_text)
            raise ValueError("Неправильный формат строки. Ожидается 'имя=значение'.")

        name_part, value_part = match.groups()

        if name_part in symbols_dict:
            raise ValueError(
                f"Неправильный имя параметраю Ононе должно совпадать не с каким из {list(symbols_dict.keys())}")
        elif not name_part:
            raise ValueError(f"Строка не должна быть пустой")
        # Преобразуем значение в float или int
        if '.' in value_part:  # Если значение содержит точку
            value = float(value_part)
        else:  # Если целое число
            value = int(value_part)
        params_kwargs[name_part] = value_part
        print([name_part, value])
    print('end of params -_-')


def todo():
    global params_kwargs, table_info, scrolled_text_info

    scrolled_text_info.delete('1.0', tk.END)
    os.makedirs(SAVE_IMAGES_DIR, exist_ok=True)
    for path in os.listdir(SAVE_IMAGES_DIR):
        p = os.path.join(SAVE_IMAGES_DIR, path)
        os.remove(p)

    # clear_all_hidden_params()

    eq_x = entry_X.get().strip().lower()
    eq_x = sym.sympify(eq_x, locals=symbols_dict)

    eq_y = entry_Y.get().strip().lower()
    eq_y = sym.sympify(eq_y, locals=symbols_dict)

    func_osn = entry_OSN.get().strip().lower()
    func_osn = sym.sympify(func_osn, locals=symbols_dict)

    parametrs_parse()

    eq_x = eq_x.subs(params_kwargs)
    eq_y = eq_y.subs(params_kwargs)
    func_osn = func_osn.subs(params_kwargs)

    print('eq_x', eq_x)
    print('eq_y', eq_y)
    print('eq_y', eq_y)
    print('func_osn', func_osn)
    print('symbols_dict', symbols_dict)

    s_in_x = list(map(str, eq_x.free_symbols))
    print(s_in_x, 'symbols in x')
    error_msg = set()
    print(params_kwargs, 'params_kwargs')
    for p in s_in_x:
        if (p not in symbols_dict) and (p not in params_kwargs):
            error_msg.add(p)

    if error_msg:
        messagebox.showerror(title='error',
                             message=f'задайте для отображения X для следующих параметров числовые значения (символьное выражение  пока не поддерживается): ' + " ,".join(
                                 error_msg))

        for p in error_msg:
            add_param()

            e: tk.Entry = params[-1]
            e.delete(0, 'end')
            e.insert(0, f'{p}={np.random.random():.4f}')

        return

    s_in_y = list(map(str, eq_y.free_symbols))
    print(s_in_y, 'symbols in y')
    error_msg = set()
    for p in s_in_y:
        if (p not in symbols_dict) and (p not in params_kwargs):
            error_msg.add(p)

    if error_msg:
        messagebox.showerror(title='error',
                             message='задайте для отображения Y для следующих параметров числовые значения (символьное выражение пока не поддерживается): ' + " ,".join(
                                 error_msg))

        for p in error_msg:
            add_param()

            e: tk.Entry = params[-1]
            e.delete(0, 'end')
            e.insert(0, f'{p}={np.random.random()}')

        return

    s_in_osn = list(map(str, func_osn.free_symbols))
    print(s_in_osn, 'symbols in func osn')
    error_msg = set()
    for p in s_in_osn:
        if (p not in symbols_dict) and (p not in params_kwargs):
            error_msg.add(p)

    if error_msg:
        messagebox.showerror(title='error',
                             message='задайте для фцункции оснащения для следующих параметров числовые значения (символьное выражение пока не поддерживается): ' + " ,".join(
                                 error_msg))

        for p in error_msg:
            add_param()

            e: tk.Entry = params[-1]
            e.delete(0, 'end')
            e.insert(0, f'{p}={np.random.randint(1, 3) * np.random.random():.5f}')

        return

    Kx = int(get_entry(entry_Kx))
    Sx = int(get_entry(entry_Sx))
    Sc_factorX = int(get_entry(entry_SxFactor))
    ITERATION = int(get_entry(entry_iter))

    "#########################################################"

    Kx0 = Kx
    Kxlast = Kx0 * Sc_factorX ** ITERATION
    Kxlast = int(Kxlast)

    if Kxlast >= 10000:
        messagebox.showwarning(
            title="Предупреждение о скильшком большом конечном числе ячеек по X, Y",
            message=f"Предупреждение о скильшком большом конечном числе ячеек по X, Y\n Не может превышать 5000 в виду нехватки свобобдной оперативной памяти. Конечное посчитанное число ячеек = {Kxlast}")
        ITERATION = 10
        clear_entry(entry_Kx)
        clear_entry(entry_iter)
        entry_Kx.insert('end', '2')
        entry_iter.insert('end', '10')

    #############
    # insert_entry(entry_begin_count_of_cells, Kx0*Ky0, state=True)
    # insert_entry(entry_end_count_of_cells, Kx*Ky, state=True)
    # insert_entry(entry_begin_length_of_cell_X, Dx0, state=True)
    # insert_entry(entry_begin_length_of_cell_Y, Dy0, state=True)
    # insert_entry(entry_end_length_of_cell_X, Dx, state=True)
    # insert_entry(entry_end_length_of_cell_Y, Dy, state=True)
    #############

    print('Все проверки прошли успешно')

    x_min = get_str_from_entry(entry_xmin)
    x_max = get_str_from_entry(entry_xmax)
    y_min = get_str_from_entry(entry_ymin)
    y_max = get_str_from_entry(entry_ymax)

    args = [str(eq_x).replace("**", "^"), str(eq_y).replace("**", "^"), str(func_osn).replace("**", "^"), x_min, x_max,
            y_max, y_min,
            get_str_from_entry(entry_iter), get_str_from_entry(entry_Sx), get_str_from_entry(entry_SxFactor)]
    print("args: ", args)

    print('execute: programm6.exe ' + " ".join(args))

    # Запуск процесса с передачей аргументов
    process = subprocess.Popen(
        ['programm6.exe'] + args,  # Команда с аргументами
        stdout=subprocess.PIPE,  # Перехват stdout
        stderr=subprocess.PIPE,  # Перехват stderr
        text=True  # Чтобы вывод был в виде строк (не байтов)
    )

    # async возможности здесь
    # ждём завершения
    # Чтение вывода и ошибок
    stdout, stderr = process.communicate()
    print("Return code:", process.returncode)

    if stdout:
        print("Output:", stdout)
    if stderr:
        print("Errors:", stderr)

    if process.returncode != 0:
        print(f"Error: Program exited with code {process.returncode}")
        return

    with open('max_circuits.txt', 'r') as file:
        max_circuits = file.readlines()

    max_circuits = [el.split() for el in max_circuits]

    with open('max_circuits_weights.txt', 'r') as file:
        max_circuits_weights = file.readlines()
    max_circuits_weights = list(map(float, max_circuits_weights))
    with open('min_circuits.txt', 'r') as file:
        min_circuits = file.readlines()

    min_circuits = [el.split() for el in min_circuits]

    with open('min_circuits_weights.txt', 'r') as file:
        min_circuits_weights = file.readlines()
    min_circuits_weights = list(map(float, min_circuits_weights))

    scc_output = []
    with open('scc_output.txt', 'r') as file:
        for line in file.readlines():
            scc_output += [list(map(int, line.split()))]
    scc_counts = sum(len(el) for el in scc_output)

    scrolled_text_info.insert(tk.END,
                              "Коипонента номер длина/длина ЦРМ [минимальная характеристика, максимальная характерситика]\n")
    for i in range(len(max_circuits)):
        scrolled_text_info.insert(tk.END,
                                  f"Компонента {i + 1}/{len(scc_output)} длины {len(scc_output[i])}/{scc_counts}: [{min_circuits_weights[i]:.9f}, {max_circuits_weights[i]:.9f}]\n")
        scrolled_text_info.insert(tk.END,
                                  f"Максимальный цикл (длина = {len(max_circuits[i])}) для компонетны {i + 1}: {' , '.join(max_circuits[i])}\n")
        scrolled_text_info.insert(tk.END,
                                  f"Минимальный цикл (длина = {len(min_circuits[i])}) для компонетны {i + 1}: {' , '.join(min_circuits[i])}\n\n\n")

    # Считывание данных из файла
    with open('output.txt', 'r') as file:
        # Чтение всех строк в файл
        lines = file.readlines()

    # Обработка данных
    # Убираем символы новой строки и лишние пробелы
    lines = [line.strip() for line in lines]
    Sx, Sy, K, Fx, Fy, x0, x1, y0, y1, time = lines
    Sx, Sy, K, Fx, Fy, x0, x1, y0, y1, time = float(Sx), float(Sy), int(K), Fx, Fy, float(x0), float(x1), float(
        y0), float(y1), float(time)

    scrolled_text_info.insert(tk.END, f"Время выполнения: {time} (секунд)")
    root.update_idletasks()

    subprocess.Popen([
        r'C:\Users\alexey\anaconda3\python.exe',  # Путь к интерпретатору Python
        r'D:\newProject\modelirovanie\max dliny cycle\va_with_colos.py',  # Путь к Python-скрипту,
        str(func_osn).replace('**', '^'),
    ])


def load_default():
    global params, param_index, combo_box_otobragenii
    load_default_mod(event=None)


def load_default_mod(event):
    global params, param_index, otobrageniya_dict, combo_box_otobragenii, scrolled_text_info
    while param_index > 0:
        del_param()

    # clear_all_hidden_params()
    name = combo_box_otobragenii.get()
    otobragenie = otobrageniya_dict[name]

    entry_X.delete(0, 'end')
    entry_X.insert(0, otobragenie["X"])

    entry_Y.delete(0, 'end')
    entry_Y.insert(0, otobragenie["Y"])

    entry_OSN.delete(0, 'end')
    entry_OSN.insert(0, "x*x + y*y")

    pars = otobragenie["PARAMS"]
    if len(pars) > 0:
        add_param()
    for p in pars:
        e: tk.Entry = params[-1]
        e.delete(0, 'end')
        e.insert(0, p)

        add_param()
    del_param()

    # clear_entry(entry_Kx)
    # entry_Kx.insert('end', '1')

    # clear_entry(entry_Ky)
    # entry_Ky.insert('end', '100')

    clear_entry(entry_Sx)
    entry_Sx.insert('end', '7')

    # clear_entry(entry_Sy)
    # entry_Sy.insert('end', '5')

    clear_entry(entry_xmin)
    entry_xmin.insert('end', '-2.0')

    clear_entry(entry_xmax)
    entry_xmax.insert('end', '2.0')

    clear_entry(entry_ymin)
    entry_ymin.insert('end', '-2.0')

    clear_entry(entry_ymax)
    entry_ymax.insert('end', '2.0')

    clear_entry(entry_SxFactor)
    entry_SxFactor.insert('end', '2')

    # clear_entry(entry_SyFactor)
    # entry_SyFactor.insert('end', '2')

    clear_entry(entry_iter)
    entry_iter.insert('end', '10')

    scrolled_text_info.delete('1.0', tk.END)

    # clear_entry(entry_maxiter)
    # clear_entry(entry_Kiter)
    # entry_maxiter.insert('end', '10')
    # entry_Kiter.insert('end', '10')


add_param_btn = tk.Button(frame_with_params_info, text='Добавить параметр', font=('system', 10, 'bold'),
                          command=add_param)
add_param_btn.grid(row=0, column=0, sticky='we')
del_param_btn = tk.Button(frame_with_params_info, text='Удалить параметр', font=('system', 10, 'bold'),
                          command=del_param)
del_param_btn.grid(row=0, column=1, sticky='we')

load_param_btn = tk.Button(frame_with_params_info, text='Загрузить', font=('system', 10, 'bold'),
                           command=load_default)
load_param_btn.grid(row=0, column=2, sticky='we')

combo_box_otobragenii = ttk.Combobox(frame_with_params_info, values=list(otobrageniya_dict.keys()), state='readonly')
combo_box_otobragenii.current(0)
combo_box_otobragenii.focus()
combo_box_otobragenii.grid(row=0, column=5, sticky='we')
combo_box_otobragenii.bind('<<ComboboxSelected>>', load_default_mod)


def clear_otobragenie():
    global params, param_index, scrolled_text_info
    global table_info
    while param_index > 0:
        del_param()

    entry_X.delete(0, 'end')
    entry_Y.delete(0, 'end')

    clear_entry(entry_Kx)
    # clear_entry(entry_Ky)
    clear_entry(entry_Sx)
    # clear_entry(entry_Sy)
    clear_entry(entry_xmin)
    clear_entry(entry_xmax)
    clear_entry(entry_ymin)
    clear_entry(entry_ymax)
    clear_entry(entry_SxFactor)
    # clear_entry(entry_SyFactor)
    clear_entry(entry_iter)

    # for item in table_info.get_children(""):
    #     table_info.delete(item)

    scrolled_text_info.delete('1.0', 'end')

    root.update_idletasks()
    # root.update()


def clear_absolutli_all():
    clear_otobragenie()
    # clear_all_hidden_params()


clear_otobragenie_btn = tk.Button(frame_with_params_info, text='Удалить отображение полностью',
                                  font=('system', 10, 'bold'),
                                  command=clear_otobragenie)
clear_otobragenie_btn.grid(row=0, column=6, sticky='we')

clear_params_btn = tk.Button(frame_with_params_info, text='Удалить абсолютна все заполнения',
                             font=('system', 10, 'bold'),
                             command=clear_absolutli_all)
clear_params_btn.grid(row=0, column=7, sticky='we')

frame_with_table_info = tk.Frame(root)
frame_with_table_info.pack(anchor='n')

frame_control_buttons = tk.Frame(root)
frame_control_buttons.pack(expand=True, fill='both')

for i in range(1): frame_control_buttons.grid_rowconfigure(index=i, weight=1)
for i in range(1): frame_control_buttons.grid_columnconfigure(index=i, weight=1)
todo_param_btn = tk.Button(frame_control_buttons, text='Посчитать', font=('system', 10, 'bold'),
                           command=todo)
todo_param_btn.grid(row=0, column=0, sticky="nsew")

frame_with_text_info = tk.Frame(root)

# Добавление прокручиваемого текстового поля
scrolled_text_info = scrolledtext.ScrolledText(
    frame_with_text_info,
    wrap=tk.WORD,  # Перенос текста по словам
    height=20,  # Высота поля в строках
    font=("Times New Roman", 12)  # Шрифт и размер текста
)
scrolled_text_info.pack(padx=10, pady=10, expand=True, fill='both')
frame_with_text_info.pack(expand=True, fill='both')
# Явно вызываем функцию обработчика, чтобы обработать значение по умолчанию
load_default_mod(None)  # Передаем None, так как функция ожидает аргумент события
root_main.mainloop()
