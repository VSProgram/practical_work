import pyodbc
import tkinter as tk
from tkinter import *
from tkinter import messagebox
from tkinter import ttk
import tkinter as tk
from tkinter import ttk, messagebox
import pyodbc  
from db import DataB
from PIL import Image, ImageTk
from dotenv import load_dotenv
import os

load_dotenv()



class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("База данных продуктов")
        self.geometry("800x600")

        #Главный контейнер
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        #Верхняя панель с кнопкой подключиться
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill="x", pady=(0, 10))

        btn_connect = ttk.Button(top_frame, text="Подключиться", command=self.open_connect_dialog)
        btn_connect.pack(side="left", padx=5)

        #Основной разделитель
        split_frame = ttk.Frame(main_frame)
        split_frame.pack(fill="both", expand=True)

        #Левая панель (ввод данных)
        left_panel = ttk.Frame(split_frame, width=250)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)

        #Поля ввода
        ttk.Label(left_panel, text="ID").pack(anchor="w", pady=(5, 0))
        self.entry_id = ttk.Entry(left_panel)
        self.entry_id.pack(fill="x", pady=(0, 5))

        ttk.Label(left_panel, text="Наименование").pack(anchor="w", pady=(5, 0))
        self.entry_name = ttk.Entry(left_panel)
        self.entry_name.pack(fill="x", pady=(0, 5))

        ttk.Label(left_panel, text="Категория").pack(anchor="w", pady=(5, 0))
        self.combo_category = ttk.Entry(left_panel)
        self.combo_category.pack(fill="x", pady=(0, 5))

        #Кнопки добавить и обновить
        btn_frame_top = ttk.Frame(left_panel)
        btn_frame_top.pack(fill="x", pady=(10, 5))

        btn_add = ttk.Button(btn_frame_top, text="Добавить", command=self.add_data)
        btn_add.pack(side="left", expand=True, fill="x", padx=(0, 5))

        btn_refresh = ttk.Button(btn_frame_top, text="Обновить", command=self.refresh_data)
        btn_refresh.pack(side="left", expand=True, fill="x", padx=(5, 0))

        #Кнопки изменить и удалить
        btn_frame_bottom = ttk.Frame(left_panel)
        btn_frame_bottom.pack(fill="x", pady=(10, 0))

        btn_edit = ttk.Button(btn_frame_bottom, text="Изменить", command=self.edit_data)
        btn_edit.pack(fill="x", pady=(0, 5))

        btn_delete = ttk.Button(btn_frame_bottom, text="Удалить", command=self.delete_data)
        btn_delete.pack(fill="x", pady=(0, 5))

        btn_delete = ttk.Button(btn_frame_bottom, text="Показать фото", command=self.image_data)
        btn_delete.pack(fill="x", pady=(0, 5))


        #Правая панель 
        right_panel = ttk.Frame(split_frame)
        right_panel.pack(side="right", fill="both", expand=True)

        self.text_display = tk.Text(right_panel, wrap="word", font=("Courier", 10))
        self.text_display.pack(fill="both", expand=True)

        #Нижняя панель с экспортом
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill="x", pady=(10, 0))

        btn_export_word = ttk.Button(bottom_frame, text="Экспорт в Word", command=self.export_word)
        btn_export_word.pack(side="left", expand=True, fill="x", padx=5)

        btn_export_pdf = ttk.Button(bottom_frame, text="Экспорт в PDF", command=self.export_pdf)
        btn_export_pdf.pack(side="left", expand=True, fill="x", padx=5)

        self.db_connection = None
    def image_data(self):
        id_val = self.entry_id.get().strip()
        result = self.db_connection.show_image(id_val)

        path = result[0][0].strip()
        img = Image.open(path)
        max_width, max_height = 600, 400
        img.thumbnail((max_width, max_height))
        photo = ImageTk.PhotoImage(img)
        dialog = tk.Toplevel(self)
        dialog.title(f"Фото (ID={id_val})")
        dialog.geometry(f"{img.width}x{img.height + 30}")
        dialog.transient(self)
        dialog.grab_set()
        label = tk.Label(dialog, image=photo)
        label.image = photo  
        label.pack(padx=10, pady=10)
         
        ttk.Button(dialog, text="Закрыть", command=dialog.destroy).pack(pady=(0, 5))

        
    def open_connect_dialog(self):

        dialog = tk.Toplevel(self)
        dialog.title("Подключение к базе данных")
        dialog.geometry("350x250")
        dialog.transient(self)
        dialog.grab_set() 

        # Адрес сервера
        ttk.Label(dialog, text="Адрес сервера").grid(row=0, column=0, sticky="w", padx=10, pady=(10, 0))
        entry_server = ttk.Entry(dialog)
        entry_server.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 5))


        # Имя базы данных
        ttk.Label(dialog, text="Имя базы данных").grid(row=2, column=0, sticky="w", padx=10, pady=(5, 0))
        entry_db = ttk.Entry(dialog)
        entry_db.grid(row=3, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 5))


        # Логин
        ttk.Label(dialog, text="Логин").grid(row=4, column=0, sticky="w", padx=10, pady=(5, 0))
        entry_login = ttk.Entry(dialog)
        entry_login.grid(row=5, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 5))


        # Пароль
        ttk.Label(dialog, text="Пароль").grid(row=6, column=0, sticky="w", padx=10, pady=(5, 0))
        entry_password = ttk.Entry(dialog, show="*")
        entry_password.grid(row=7, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 5))

        # Кнопка подключиться
        def connect_action():
            server = entry_server.get().strip()
            database = entry_db.get().strip()
            login = entry_login.get().strip()
            password = entry_password.get().strip()

            if not server or not database or not login:


                try:

                    driver = os.getenv('DB_DRIVER')
                    table = os.getenv('DB_TABLE')
                    database = os.getenv('DB_NAME')
                    server = os.getenv('DB_SERVER')
                    if login and password:
                        conn_str = f"DRIVER={driver};SERVER={server};DATABASE={database};UID={login};PWD={password};"
                        trusted_connection = "no"
                    else:
                        conn_str = f"DRIVER={driver};SERVER={server};DATABASE={database};Trusted_Connection=yes;"
                        trusted_connection = "yes"

                    db = DataB(driver, server, database, trusted_connection, table)

                    self.db_connection = db

                    dialog.destroy()

                    self.refresh_data()
                    messagebox.showinfo("Подключение успешно!")

                except Exception as e:
                    messagebox.showerror("Ошибка подключения", f"Не удалось подключиться:{e}")

        btn_connect = ttk.Button(dialog, text="Подключиться", command=connect_action)
        btn_connect.grid(row=8, column=0, columnspan=2, pady=10)

        # Центрируем диалог
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.winfo_y() + (self.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

    def refresh_data(self):
        if not self.db_connection:
            messagebox.showwarning("Ошибка", "Сначала подключитесь к базе данных!")
            return

        try:
            data = self.db_connection.select_data()
            print(data)
            self.text_display.delete(1.0, tk.END)
            if data:
                for row in data:
                    self.text_display.insert(tk.END, f"{row}\n")
            else:
                self.text_display.insert(tk.END, "Данные отсутствуют.\n")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные:\n{e}")

    def add_data(self):
        if not self.db_connection:
            messagebox.showwarning("Ошибка", "Сначала подключитесь к базе данных!")
            return

        name = self.entry_name.get().strip()
        category = self.combo_category.get().strip()

        if not name or not category:
            messagebox.showwarning("Ошибка", "Заполните все поля!")
            return

        if self.db_connection.add_data(name, category):
            messagebox.showinfo("Успех", "Данные успешно добавлены!")
            self.refresh_data()
            self.entry_name.delete(0, tk.END)
            self.combo_category.set("")
        else:
            messagebox.showerror("Ошибка", "Не удалось добавить данные.")

    def edit_data(self):
        if not self.db_connection:
            messagebox.showwarning("Ошибка", "Сначала подключитесь к базе данных!")
            return
        id_val = self.entry_id.get().strip()
        name = self.entry_name.get().strip()
        category = self.combo_category.get().strip()

        if self.db_connection.edit_data(name = name,ID=id_val,cat_ID=category,table = 'bakatuevbfbo.dbo.product'):
            messagebox.showinfo("Успех", "Данные успешно добавлены!")
            self.refresh_data()
            self.entry_id.delete(0, tk.END)
            self.entry_name.delete(0, tk.END)
            self.combo_category.set("")

        if not id_val.isdigit():
            messagebox.showwarning("Ошибка", "Введите корректный ID!")
            return

    def delete_data(self):
        if not self.db_connection:
            messagebox.showwarning("Ошибка", "Сначала подключитесь к базе данных!")
            return

        id_val = self.entry_id.get().strip()
        if not id_val.isdigit():
            messagebox.showwarning("Ошибка", "Введите корректный ID!")
            return

        if messagebox.askyesno("Удаление", f"Удалить запись с ID={id_val}?"):
            if self.db_connection.delete_data(id_val):
                messagebox.showinfo("Успех", "Запись удалена!")
                self.refresh_data()
                self.entry_id.delete(0, tk.END)
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить запись.")

    def export_word(self):
        if not self.db_connection:
            messagebox.showwarning("Ошибка", "Сначала подключитесь к базе данных!")
            return

        if self.db_connection.import_word():
            messagebox.showinfo("Успех", "Отчёт сохранён в test_docx.docx")
        else:
            messagebox.showerror("Ошибка", "Не удалось экспортировать в Word.")

    def export_pdf(self):
        if not self.db_connection:
            messagebox.showwarning("Ошибка", "Сначала подключитесь к базе данных!")
            return

        if self.db_connection.import_pdf():
            messagebox.showinfo("Успех", "Отчёт сохранён в test_pdf.pdf")
        else:
            messagebox.showerror("Ошибка", "Не удалось экспортировать в PDF.")


if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()
