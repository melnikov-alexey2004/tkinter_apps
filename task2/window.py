import tkinter as tk
import tkinter.ttk as ttk
import os.path, os, cv2
from PIL import Image
import matplotlib.pyplot as plt
from tkinter.scrolledtext import ScrolledText
from tkinter import filedialog, messagebox
from PIL import ImageTk, Image, ImageDraw, ImageFont
import numpy as np
from typing import Union

class ScrollFrame():
    def __init__(self, master=None, **kwargs):
        self.master = master
        self.container = tk.Frame(master=self.master, **kwargs)
        self.container.config(background='white')
        self.canvas = tk.Canvas(self.container)
        self.canvas.config(background='white')
        self.scrollbar = tk.Scrollbar(self.container, orient="vertical", command=self.canvas.yview)
        # contents of the scrollable frame change
        self.scrollable_frame = tk.Frame(self.canvas)
        self.scrollable_frame.config(background='white')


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
class CustomTkText():
    def __init__(self, master=None, *a, **kw):
        self.master_ = master
        self.master = tk.Frame(master)
        # todo: сложно описать. но проблема с пререкрытием событий при наведении мыши
        # self.is_enter_top = False
        for i in range(2): self.master.rowconfigure(index=i, weight=1, minsize=20)
        for i in range(2): self.master.columnconfigure(index=i, weight=1, minsize=20)
        self.text_frame = tk.Text(self.master, *a, **kw)
        self.scrollbar_axis_y = ttk.Scrollbar(self.master, orient="vertical", command=self.text_frame.yview)
        self.scrollbar_axis_x = ttk.Scrollbar(self.master, orient="horizontal", command=self.text_frame.xview)
        self.text_frame['yscrollcommand'] = self.scrollbar_axis_y.set
        self.text_frame['xscrollcommand'] = self.scrollbar_axis_x.set
        self.text_frame.grid(row=0, column=0, sticky='nsew', padx=10, pady=10)
        self.scrollbar_axis_y.grid(row=0, column=1, sticky='ns', rowspan=2)
        self.scrollbar_axis_x.grid(row=1, column=0, sticky='ew', columnspan=2)
        self.master.bind('<Enter>', self._bound_to_mousewheel)
        self.master.bind('<Leave>', self._unbound_to_mousewheel)

    def pack(self, *a, **kw):
        self.master.pack(*a, **kw)

    def __getattr__(self, item):
        # if method is not exist
        # if callable(item):
        method = getattr(self.text_frame, item)
        return method

        # raise AttributeError(item)

    def _bound_to_mousewheel(self, event):
        # print('in text enter')
        self.master.bind("<MouseWheel>", self._on_mousewheel)

    def _unbound_to_mousewheel(self, event):
        self.master.unbind("<MouseWheel>")

    def _on_mousewheel(self, event):
        self.text_frame.yview_scroll(int(-1 * (event.delta / 120)), "units")


class ColumnImage():
    def __init__(self, master: tk.Frame = None, image: Union[Image.Image, np.ndarray, str] = None) -> None:
        self.HH = 100
        self.WW = 100
        self.REP = 25
        self.step_size=1

        if master is None:
            self.master = tk.Frame(root)
        else:
            self.master = master
        if isinstance(image, type(Image)):
            raise Exception
        elif isinstance(image, type(np.array)):
            raise Exception
        elif isinstance(image, str):
            # is path
            self.image_path = image
            self.image_rgb = Image.open(image, 'r').resize((self.WW, self.HH))
            self.image = self.image_rgb.convert('L')
            self.obuch_matrix = np.asarray(self.image)

        # tk.Label(master, text='delta scaler').pack()
        # self.delta_scaler = tk.DoubleVar(value=20)
        # self.scaler = tk.Scale(master, from_=0, to=255, resolution=0.5, variable=self.delta_scaler, orient="horizontal",
        #                        command=self.change)
        # self.scaler.pack()
        #
        # tk.Label(master, text='ro scaler').pack()
        # self.ro_scaler = tk.DoubleVar(value=0.2)
        # self.scaler2 = tk.Scale(master, from_=0., to=1., resolution=0.01, variable=self.ro_scaler, orient="horizontal",
        #                         command=self.change)
        # self.scaler2.pack()

        tk.Label(master, text='image').pack()
        self.ph_img = ImageTk.PhotoImage(self.image_rgb)
        self.img_widget = tk.Label(master, image=self.ph_img, borderwidth=5, cursor='dot', relief='ridge')
        self.img_widget.pack()

        tk.Label(master, text='обучающаяся матрица').pack()
        self.img_obuch = ImageTk.PhotoImage(self.image)
        self.img_obuch_widget = tk.Label(master, image=self.img_obuch, borderwidth=5, cursor='dot', relief='ridge')
        self.img_obuch_widget.pack()

        tk.Label(master, text='бинарнная матрица').pack()
        self.img_bin = ImageTk.PhotoImage(Image.new('L', (self.WW, self.HH), color='black'))
        self.img_bin_widget = tk.Label(master, image=self.img_bin, borderwidth=5, cursor='dot', relief='ridge')
        self.img_bin_widget.pack()

        tk.Label(master, text='эталонный вектор').pack()
        self.img_et_vec = ImageTk.PhotoImage(Image.new('L', (self.WW, self.REP), color='black'))
        self.img_et_vec_widget = tk.Label(master, image=self.img_et_vec, borderwidth=5, cursor='dot', relief='ridge')
        self.img_et_vec_widget.pack()

        # Text section
        # Text = tk.Text
        # Text = ScrolledText
        Text = CustomTkText
        # params_ = dict(master=master, font=("Times New Roman", 10), wrap='none', state=tk.DISABLED, height=1)
        params_ = dict(master=master, font=('monospace', 10, 'bold'), wrap='none', state=tk.DISABLED, height=1)
        params = params_ | dict(height=10)
        tk.Label(master, text='значения обуч. матрицы').pack()
        self.text_obuch_matr = Text(**params)
        self.text_obuch_matr.pack()

        tk.Label(master, text='значения границ NDK').pack()
        self.text_boundaries_ndk = Text(**params_)
        self.text_boundaries_ndk.pack()

        tk.Label(master, text='значения mean').pack()
        self.text_boundaries_mean = Text(**params_)
        self.text_boundaries_mean.pack()

        tk.Label(master, text='значения границ VDK').pack()
        self.text_boundaries_vdk = Text(**params_)
        self.text_boundaries_vdk.pack()

        tk.Label(master, text='значения бинарной матрицы').pack()
        self.text_bim_matrix = Text(**params)
        self.text_bim_matrix.pack()

        tk.Label(master, text='значения эталонного вектора').pack()
        self.text_et_vector = Text(**params_)
        self.text_et_vector.pack()
    def lock(self, text_widget):
        text_widget.config(state=tk.DISABLED)
    def unlock(self, text_widget):
        text_widget.config(state=tk.NORMAL)
    def numpy_to_text(self, matrix_or_vector_, formats: str=None) -> str:
        step_size = self.step_size
        ret_str = ""
        if matrix_or_vector_.ndim == 1:
            matrix_or_vector = matrix_or_vector_[None, ::step_size]
        elif matrix_or_vector_.ndim == 2:
            matrix_or_vector = matrix_or_vector_[::step_size, ::step_size]
        else: raise Exception
        for row in matrix_or_vector:
            ret_str = ret_str + " ".join(map(formats.format, row)) + '\n'
        return ret_str.rstrip()
    def insert_matrix_in_text_widget(self, text_widget, *args, **kw):
        self.unlock(text_widget)
        txt = self.numpy_to_text(*args, **kw)
        text_widget.delete('1.0', 'end')
        text_widget.insert('end', txt)
        self.lock(text_widget)
    def change(self, *args):
        gray_img = np.asarray(self.image)

        delta = self.delta_scaler.get()
        ro = self.ro_scaler.get()

        binary_img = np.zeros_like(gray_img)

        mean_by_columns = np.mean(gray_img, axis=0)
        upper_bounds = np.clip(mean_by_columns + delta, 0, 256).astype(np.uint16)
        lower_bounds = np.clip(mean_by_columns - delta, 0, 256).astype(np.uint16)
        mean_by_columns = mean_by_columns.astype(np.uint8)

        for i, (mean, lower_bound, upper_bound) in enumerate(zip(mean_by_columns, lower_bounds, upper_bounds)):
            binary_img[:, i] = np.where((gray_img[:, i] >= lower_bound) & (gray_img[:, i] < upper_bound), 1, 0)

        et_vector = np.sum(binary_img, axis=0)
        et_vector = np.where(et_vector >= ro * self.HH, 1, 0).astype(np.uint8)

        self.img_bin = ImageTk.PhotoImage(Image.fromarray(binary_img * 255))
        self.img_et_vec = ImageTk.PhotoImage(Image.fromarray(np.repeat(et_vector[None, :]*255, self.REP, axis=0)))
        self.img_bin_widget.config(image=self.img_bin)
        self.img_et_vec_widget.config(image=self.img_et_vec)

        self.insert_matrix_in_text_widget(self.text_obuch_matr, self.obuch_matrix, formats='{: <3d}')
        self.insert_matrix_in_text_widget(self.text_boundaries_vdk, lower_bounds, formats='{: <3d}')
        self.insert_matrix_in_text_widget(self.text_boundaries_mean, mean_by_columns, formats='{: <3d}')
        self.insert_matrix_in_text_widget(self.text_boundaries_ndk, upper_bounds, formats='{: <3d}')
        self.insert_matrix_in_text_widget(self.text_bim_matrix, binary_img, formats='{: <2d}')
        self.insert_matrix_in_text_widget(self.text_et_vector, et_vector, formats='{: <2d}')

class FullColumn():
    def __init__(self, master: tk.Frame = None, image: Union[Image.Image, np.ndarray, str] = None) -> None:

        self.upper_part = tk.Frame(master)

        tk.Label(master, text='delta scaler').pack()
        self.delta_scaler = tk.DoubleVar(value=20)
        self.scaler = tk.Scale(master, from_=0, to=255, resolution=0.5, variable=self.delta_scaler, orient="horizontal",
                               command=self.change)
        self.scaler.pack()

        tk.Label(master, text='ro scaler').pack()
        self.ro_scaler = tk.DoubleVar(value=0.2)
        self.scaler2 = tk.Scale(master, from_=0., to=1., resolution=0.01, variable=self.ro_scaler, orient="horizontal",
                                command=self.change)
        self.scaler2.pack()


        self.container = ScrollFrame(master)
class Tools():
    def __init__(self, master=None, ref=None) -> None:
        self.root_master = master
        self.ref = ref
        self.master = tk.Frame(master)
        tk.Label(self.master, text='delta scaler').pack()
        self.delta_scaler = tk.DoubleVar(value=20)
        self.scaler = tk.Scale(self.master, from_=0, to=255, resolution=0.2, variable=self.delta_scaler, orient="horizontal",
                               command=self.ref.change, length=350)
        self.scaler.pack()
        self.ref.delta_scaler = self.delta_scaler

        tk.Label(self.master, text='ro scaler').pack()
        self.ro_scaler = tk.DoubleVar(value=0.2)
        self.scaler2 = tk.Scale(self.master, from_=0., to=1., resolution=0.01, variable=self.ro_scaler, orient="horizontal",
                                command=self.ref.change, length=350)
        self.scaler2.pack()
        self.ref.ro_scaler = self.ro_scaler

        self.but = tk.Button(self.master, text='Open image', cursor='hand2', relief='groove',
                             borderwidth=5, command=self.open_image_dialog)
        self.but.pack()

        tk.Label(self.master, text="Method").pack()
        self.method_var = tk.StringVar(value="Grayscale")
        self.ref.method_var = self.method_var
        self.method_menu = ttk.Combobox(self.master, textvariable=self.method_var, state='readonly',
                                   values=["Grayscale", "Red Channel", "Green Channel", "Blue Channel"])
        self.method_menu.bind("<<ComboboxSelected>>", self.main_update)
        self.method_menu.pack()
        self.main_update()
    def open_image_dialog(self):
        INCLUDES = r'D:\vsCodeProjects\2\data'
        FILES = [('Image Files', '*.jpeg'), ('Image Files', '*.jpg'), ('Image Files', '*.png'),
                 ('Image Files', '*.ico'),
                 ('JPEG Files', '*.jpeg'), ('JPG Files', '*.jpg'), ('PNG Files', '*.png'), ('ICO Files', '*.ico'),
                 ('All files', '*.*')]
        file_path = filedialog.askopenfilename(initialdir=INCLUDES, filetypes=FILES, title='Load image')
        if file_path:
            img = Image.open(file_path).resize((self.ref.WW, self.ref.HH), Image.Resampling.LANCZOS)
            self.ref.image_rgb = img

            method = self.method_var.get()
            if method == "Grayscale":
                img2 = img.convert('L')
            elif method == "Red Channel":
                img2 = img.split()[0]
            elif method == "Green Channel":
                img2 = img.split()[1]
            elif method == "Blue Channel":
                img2 = img.split()[2]
            else:
                raise Exception
            self.ref.image = img2

            self.ref.ph_img = ImageTk.PhotoImage(self.ref.image_rgb)
            self.ref.img_widget.config(image=self.ref.ph_img)

            self.ref.img_obuch = ImageTk.PhotoImage(self.ref.image)
            self.ref.img_obuch_widget.config(image=self.ref.img_obuch)
            # self.ref.master.update_idletasks()
            self.main_update()

    def main_update(self, *event):
        # print([*event])
        self.ref.change()
    def grid(self, *a, **kw):
        self.master.grid(*a, **kw)

root = tk.Tk()
root.title('')
root.update_idletasks()
root.geometry('600x600')

container = ScrollFrame(root)
container2 = ScrollFrame(root)
container3 = ScrollFrame(root)
dir = r'data'
paths = [os.path.join(dir, f'{i+1}.jpg') for i in range(3)]

cimage = ColumnImage(container.scrollable_frame, paths[0])
cimage2 = ColumnImage(container2.scrollable_frame, paths[1])
cimage3 = ColumnImage(container3.scrollable_frame, paths[2])

tools = Tools(root, ref=cimage)
tools2 = Tools(root, ref=cimage2)
tools3 = Tools(root, ref=cimage3)

for i in range(3): root.columnconfigure(index=i, weight=1)
# root.rowconfigure(index=0, weight=1)
root.rowconfigure(index=0, weight=1)
root.rowconfigure(index=1, weight=15)

tools.grid(row=0, column=0, sticky='ns')
tools2.grid(row=0, column=1, sticky='ns')
tools3.grid(row=0, column=2, sticky='ns')

container.grid(row=1, column=0, sticky='ns')
container2.grid(row=1, column=1, sticky='ns')
container3.grid(row=1, column=2, sticky='ns')


# root.attributes("-fullscreen", True)
root.bind('<KeyPress-q>', lambda event: root.destroy()) # 'q'
root.mainloop()

# todo: refactor code
#         method = self.method_var.get()
#         if method == "Grayscale":
#             img2 = self.image_rgb.convert('L')
#         elif method == "Red Channel":
#             img2 = self.image_rgb.split()[0]
#         elif method == "Green Channel":
#             img2 = self.image_rgb.split()[1]
#         elif method == "Blue Channel":
#             img2 = self.image_rgb.split()[2]
#         else:
#             raise Exception
#         self.image = img2
#
#         self.ph_img = ImageTk.PhotoImage(self.image_rgb)
#         self.img_widget.config(image=self.ph_img)
#
#         self.img_obuch = ImageTk.PhotoImage(self.image)
#         self.img_obuch_widget.config(image=self.img_obuch)