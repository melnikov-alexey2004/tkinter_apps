import subprocess
from tkinter import messagebox
import os.path
import numpy as np
import re
from tkinter import scrolledtext
import tkinter as tk
import tkinter.ttk as ttk
import sympy as sym
from logic import *

X, Y, x, y, Z, z = sym.symbols('X Y x y Z z', real=True)
readonlybackground_color = 'gray85'
symbols_dict = locals()
symbols_dict = {key: symbols_dict[key] for key in ['X', 'Y', 'x', 'y', 'Z', 'z']}
otobrageniya_dict = get_otobrageniya()

root_main = tk.Tk()
root_main.config(bg="#FFFFFF")
root_main.geometry("1600x600+100+100")
root_main.title("Вычисление инвариантной меры методом балансировки")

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
tk.Label(frame_with_input, text='отображение по X', justify='center', font=FONT_FOR_INPUT).grid(row=0, column=0, sticky='nsew')
tk.Label(frame_with_input, text='отображение по Y', justify='center', font=FONT_FOR_INPUT).grid(row=0, column=1, sticky='nsew')

entry_X = tk.Entry(frame_with_input, justify='left', font=FONT_FOR_INPUT, relief='groove', borderwidth=5)
entry_X.grid(row=1, column=0, sticky='nsew', padx=(5, 10))
entry_Y = tk.Entry(frame_with_input, justify='left', font=FONT_FOR_INPUT, relief='groove', borderwidth=5)
entry_Y.grid(row=1, column=1, sticky='nsew', padx=(10, 5))

tk.Label(frame_with_input, text='Параметры', justify=tk.CENTER, font=FONT_FOR_INPUT).grid(row=2, column=0, columnspan=2, sticky='nsew')
for i in range(3):
    frame_with_input.rowconfigure(index=i, weight=1)
for j in range(2):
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
entry_Kx.insert(0, 'Количество ячеек по X = ')
entry_Kx.config(validate="key", validatecommand=check)
entry_Kx.grid(row=0, column=0, sticky='we')

entry_Ky = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_Ky.insert(0, 'Количество ячеек по Y = ')
entry_Ky.config(validate="key", validatecommand=check)
entry_Ky.grid(row=0, column=1, sticky='we')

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
entry_SxFactor.insert(0, 'Новых ячеек по X = ')
entry_SxFactor.config(validate="key", validatecommand=check)
entry_SxFactor.grid(row=4, column=0, sticky='we')

entry_SyFactor = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_SyFactor.insert(0, 'Новых ячеек по Y = ')
entry_SyFactor.config(validate="key", validatecommand=check)
entry_SyFactor.grid(row=4, column=1, sticky='we')


entry_iter = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_iter.insert(0, 'Количество итераций для приближения ЦРМ = ')
entry_iter.config(validate="key", validatecommand=check)
entry_iter.grid(row=5, column=0, sticky='we')

entry_maxiter = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_maxiter.insert(0, 'Количество итераций в ходе которых выполняется удовлетворения полного количества условий = ')
entry_maxiter.config(validate="key", validatecommand=check)
entry_maxiter.grid(row=5, column=1, sticky='we')

entry_Kiter = tk.Entry(frame_with_hyperparams, font=FONT_FOR_HYPERPARAMS)
entry_Kiter.insert(0, 'Количество итерация для сходимости к максимальному собственному числу матрицы переходов для поулчения энтропии = ')
entry_Kiter.config(validate="key", validatecommand=check)
entry_Kiter.grid(row=6, column=0, columnspan=2, sticky='we')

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
    entry.delete(ind+2, 'end')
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
    input_value = e[ind+1:].strip()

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
    entry.insert(ind+2, str(value))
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
            raise ValueError(f"Неправильный имя параметраю Ононе должно совпадать не с каким из {list(symbols_dict.keys())}")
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

    # clear_all_hidden_params()

    eq_x = entry_X.get().strip().lower()
    eq_x = sym.sympify(eq_x, locals=symbols_dict)

    eq_y = entry_Y.get().strip().lower()
    eq_y = sym.sympify(eq_y, locals=symbols_dict)

    parametrs_parse()

    eq_x = eq_x.subs(params_kwargs)
    eq_y = eq_y.subs(params_kwargs)

    print('eq_x', eq_x)
    print('eq_y', eq_y)
    print('symbols_dict', symbols_dict)

    s_in_x = list(map(str, eq_x.free_symbols))
    print(s_in_x, 'symbols in x')
    error_msg = set()
    print(params_kwargs, 'params_kwargs')
    for p in s_in_x:
        if (p not in symbols_dict) and (p not in params_kwargs):
            error_msg.add(p)

    if error_msg:
        messagebox.showerror(title='error', message=f'задайте для отображения X для следующих параметров числовые значения (символьное выражение  пока не поддерживается): '+" ,".join(error_msg))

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

    print('Все проверки прошли успешно')
    create_dll(str(eq_x), str(eq_y), params_kwargs)
    print('асинхронка с dll отработала')
    x_min = get_str_from_entry(entry_xmin)
    x_max = get_str_from_entry(entry_xmax)
    y_min = get_str_from_entry(entry_ymin)
    y_max = get_str_from_entry(entry_ymax)
    # todo

    args = [x_min, y_max, x_max,
            y_min, get_str_from_entry(entry_iter),
            get_str_from_entry(entry_Sx),
            get_str_from_entry(entry_maxiter),
            get_str_from_entry(entry_Kiter),
            get_str_from_entry(entry_SxFactor),
            get_str_from_entry(entry_SyFactor)]
    print("args: ", args)

    print('execute: programm.exe ' + " ".join(args))

    # Открытие файла для записи вывода
    # with open("output.txt", "w") as output_file:
    #     process = subprocess.Popen(
    #         ['programm.exe'] + args,  # Команда с аргументами
    #         stdout=output_file,  # Перенаправление stdout в файл
    #         stderr=subprocess.STDOUT,  # Перенаправление stderr в тот же файл
    #         text=True  # Чтобы вывод был в виде строк (не байтов)
    #     )
    #     # Ожидание завершения процесса
    #     process.wait()
    #
    # print("Процесс завершен, вывод записан в output.txt")

    # Запуск процесса с передачей аргументов
    process = subprocess.Popen(
        ['programm.exe'] + args,  # Команда с аргументами
        stdout=subprocess.PIPE,  # Перехват stdout
        stderr=subprocess.PIPE,  # Перехват stderr
        text=True  # Чтобы вывод был в виде строк (не байтов)
    )

    # ждём завершения
    # Чтение вывода и ошибок
    stdout, stderr = process.communicate()
    print("Return code:", process.returncode)

    # if stdout:
    #     print("Output:", stdout)
    # if stderr:
    #     print("Errors:", stderr)
    stdout = str(stdout)
    print(stdout)
    table_info.insert("1.0", stdout)
    # scrolled_text_output.update_idletasks()
    table_info.update()
    # root.update_idletasks()
    root.update()

    # Запуск функции draw_matplotlib
    process_2d = subprocess.Popen(
        ['python', 'main_script.py', 'res.txt'],
        stdout=subprocess.PIPE,  # Захват stdout
        stderr=subprocess.PIPE,  # Захват stderr
        text=True  # Текстовый вывод
    )

    print("Все процессы завершены.")



def load_default():
    global params, param_index, combo_box_otobragenii
    load_default_mod(event=None)

def load_default_mod(event):
    global params, param_index, otobrageniya_dict, combo_box_otobragenii
    while param_index > 0:
        del_param()

    # clear_all_hidden_params()
    name = combo_box_otobragenii.get()
    otobragenie = otobrageniya_dict[name]

    entry_X.delete(0, 'end')
    entry_X.insert(0, otobragenie["X"])

    entry_Y.delete(0, 'end')
    entry_Y.insert(0, otobragenie["Y"])

    pars = otobragenie["PARAMS"]
    if len(pars) > 0:
        add_param()
    for p in pars:
        e: tk.Entry = params[-1]
        e.delete(0, 'end')
        e.insert(0, p)

        add_param()
    del_param()

    clear_entry(entry_Kx)
    entry_Kx.insert('end', '2')

    clear_entry(entry_Ky)
    entry_Ky.insert('end', '2')

    clear_entry(entry_Sx)
    entry_Sx.insert('end', '10')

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

    clear_entry(entry_SyFactor)
    entry_SyFactor.insert('end', '2')

    clear_entry(entry_iter)
    entry_iter.insert('end', '10')

    clear_entry(entry_maxiter)
    clear_entry(entry_Kiter)
    entry_maxiter.insert('end', '30')
    entry_Kiter.insert('end', '30')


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
# Явно вызываем функцию обработчика, чтобы обработать значение по умолчанию
load_default_mod(None)  # Передаем None, так как функция ожидает аргумент события
def clear_otobragenie():
    global params, param_index
    global table_info
    while param_index > 0:
        del_param()

    entry_X.delete(0, 'end')
    entry_Y.delete(0, 'end')

    clear_entry(entry_Kx)
    clear_entry(entry_Ky)
    clear_entry(entry_Sx)
    # clear_entry(entry_Sy)
    clear_entry(entry_xmin)
    clear_entry(entry_xmax)
    clear_entry(entry_ymin)
    clear_entry(entry_ymax)
    clear_entry(entry_SxFactor)
    clear_entry(entry_SyFactor)
    clear_entry(entry_iter)
    clear_entry(entry_maxiter)
    clear_entry(entry_Kiter)

    table_info.delete('1.0', tk.END)

    root.update_idletasks()
    # root.update()


def clear_absolutli_all():
    clear_otobragenie()
    # clear_all_hidden_params()

clear_otobragenie_btn = tk.Button(frame_with_params_info, text='Удалить отображение полностью', font=('system', 10, 'bold'),
                           command=clear_otobragenie)
clear_otobragenie_btn.grid(row=0, column=6, sticky='we')

clear_params_btn = tk.Button(frame_with_params_info, text='Удалить абсолютна все заполнения', font=('system', 10, 'bold'),
                           command=clear_absolutli_all)
clear_params_btn.grid(row=0, column=7, sticky='we')

frame_control_buttons = tk.Frame(root)
frame_control_buttons.pack(expand=True, fill='both')

for i in range(1): frame_control_buttons.grid_rowconfigure(index=i, weight=1)
for i in range(1): frame_control_buttons.grid_columnconfigure(index=i, weight=1)
todo_param_btn = tk.Button(frame_control_buttons, text='Посчитать', font=('system', 10, 'bold'),
                           command=todo)
todo_param_btn.grid(row=0, column=0, sticky="nsew")

frame_with_scrolled_text_info = tk.Frame(root)
frame_with_scrolled_text_info.pack(anchor='n', expand=True, fill='both')

# Создаем таблицу (Treeview)
table_info = scrolledtext.ScrolledText(frame_with_scrolled_text_info, font=("Arial", 12), foreground='black')
table_info.pack(fill='both', expand=True)

# Функции для обработки копирования, вставки и вырезания
def copy_text(event=None):
    try:
        table_info.event_generate("<<Copy>>")
    except tk.TclError:
        pass  # Игнорировать, если нечего копировать

def paste_text(event=None):
    try:
        table_info.event_generate("<<Paste>>")
    except tk.TclError:
        pass  # Игнорировать, если нечего вставить

def cut_text(event=None):
    try:
        table_info.event_generate("<<Cut>>")
    except tk.TclError:
        pass  # Игнорировать, если нечего вырезать

# Привязка горячих клавиш
table_info.bind("<Control-c>", copy_text)  # Ctrl+C
table_info.bind("<Control-v>", paste_text) # Ctrl+V
table_info.bind("<Control-x>", cut_text)   # Ctrl+X

root_main.mainloop()