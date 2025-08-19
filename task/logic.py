import tkinter as tk
import os
import sympy as sym
import subprocess
from tkinter import messagebox
clear_dir = 'datainfo'
# RECOMPILE = True
RECOMPILE = False
SAVE_IMAGES_DIR = 'imagesdir'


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