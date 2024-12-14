import sqlite3
import customtkinter as ctk
from tkinter import ttk
import pandas as pd

conn = sqlite3.connect("tourist.db")
cursor = conn.cursor()

root = ctk.CTk()
root.title("Админ-панель управления")
icon_path = "jolly.ico"
root.iconbitmap(icon_path)
root.after(0, lambda: root.state('zoomed'))
ctk.set_appearance_mode("System")

current_table = None
selected_record = None


def load_table_data(table_name):
    global current_table
    current_table = table_name

    for item in data_table.get_children():
        data_table.delete(item)

    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [col[1] for col in cursor.fetchall()]
    data_table["columns"] = columns

    for col in columns:
        data_table.heading(col, text=col, anchor="center")
        data_table.column(col, anchor="center")

    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    for row in rows:
        data_table.insert("", "end", values=row)


def show_record_form(action, record=None):
    global current_table
    if not current_table:
        update_status("Ошибка", "Выберите таблицу перед добавлением записи.")
        return

    form_window = ctk.CTkToplevel(root)
    form_window.title(f"{action} запись")
    form_window.geometry("400x300")
    form_window.resizable(False, False)
    form_window.transient(root)
    form_window.grab_set()

    entries = {}

    cursor.execute(f"PRAGMA table_info({current_table})")
    columns = [col[1] for col in cursor.fetchall()]

    for i, column in enumerate(columns):
        label = ctk.CTkLabel(form_window, text=column)
        label.grid(row=i, column=0, padx=10, pady=5, sticky="w")

        entry = ctk.CTkEntry(form_window)
        entry.grid(row=i, column=1, padx=10, pady=5)
        entries[column] = entry

        if action == "Редактировать" and record:
            entry.insert(0, record[i])

    def save_action():
        save_record(entries, form_window)

    save_button = ctk.CTkButton(form_window, text="Сохранить", command=save_action)
    save_button.grid(row=len(columns), columnspan=2, pady=10)


def save_record(entries, form_window):
    global current_table, selected_record
    values = [entries[col].get() for col in entries]

    cursor.execute(f"PRAGMA table_info({current_table})")
    columns = [col[1] for col in cursor.fetchall()]

    if selected_record:
        update_values = tuple(values) + (selected_record[0],)
        query = f"UPDATE {current_table} SET {', '.join([f'{col} = ?' for col in columns])} WHERE rowid = ?"
    else:  # Если это добавление
        query = f"INSERT INTO {current_table} ({', '.join(columns)}) VALUES ({', '.join(['?' for _ in columns])})"
        update_values = tuple(values)

    try:
        cursor.execute(query, update_values)
        conn.commit()
        update_status("Успешно", "Запись сохранена.")
        load_table_data(current_table)
        form_window.destroy()
    except sqlite3.Error as e:
        update_status("Ошибка", f"Не удалось сохранить запись: {e}")


def delete_record():
    selected = data_table.selection()
    if not selected:
        update_status("Ошибка", "Выберите запись для удаления.")
        return

    record = data_table.item(selected, "values")
    try:
        cursor.execute(f"DELETE FROM {current_table} WHERE rowid = ?", (record[0],))
        conn.commit()
        load_table_data(current_table)
        update_status("Успешно", "Запись удалена.")
    except sqlite3.Error as e:
        update_status("Ошибка", f"Не удалось удалить запись: {e}")


def add_record():
    global selected_record
    selected_record = None
    show_record_form("Добавить")


def edit_record():
    global selected_record
    selected = data_table.selection()
    if not selected:
        update_status("Ошибка", "Выберите запись для редактирования.")
        return

    record = data_table.item(selected, "values")
    selected_record = record
    show_record_form("Редактировать", record)


def export_popular_routes_to_excel():
    try:
        query_routes = """
            SELECT 
                c.title_country AS "Страна",
                ci.title_city AS "Город",
                h.title_hotel AS "Отель",
                SUM(d.dist_km) AS "Дистанция",
                COUNT(t.id_tour) AS "Количество туров"
            FROM 
                tour t
            JOIN 
                hotel h ON t.id_hotel = h.id_hotel
            JOIN 
                city ci ON h.id_city = ci.id_city
            JOIN 
                country c ON ci.id_country = c.id_country
            JOIN 
                route r ON t.id_route = r.id_route
            JOIN 
                distance d ON ci.id_city = d.id_city  -- Используем city для связи с distance
            GROUP BY 
                c.title_country, ci.title_city, h.title_hotel
            ORDER BY 
                COUNT(t.id_tour) DESC
            LIMIT 10;
            """

        cursor.execute(query_routes)
        popular_routes_data = cursor.fetchall()

        if not popular_routes_data:
            update_status("Ошибка", "Нет данных для популярных направлений.")
            return

        df_routes = pd.DataFrame(popular_routes_data,
                                 columns=["Страна", "Город", "Отель", "Дистанция", "Количество туров"])

        df_routes.to_excel("popular_routes.xlsx", sheet_name="Популярные маршруты", index=False)

        update_status("Успешно", "Данные экспортированы в файл popular_routes.xlsx")

    except Exception as e:
        update_status("Ошибка", f"Не удалось экспортировать данные: {e}")


def update_status(status, message):
    status_label.configure(text=f"{status}: {message}")
    if status == "Ошибка":
        status_label.configure(text_color="coral3")
    else:
        status_label.configure(text_color="palegreen3")


frame_table = ctk.CTkFrame(root)
frame_table.pack(padx=10, pady=10)

table_label = ctk.CTkLabel(frame_table, text="Выберите таблицу:")
table_label.pack(pady=10, padx=10, side=ctk.LEFT)

table_selector = ctk.CTkOptionMenu(frame_table, values=["app_user", "country",
                                                        "city", "hotel", "airport",
                                                        "distance", "route", "tour"],
                                   command=load_table_data)
table_selector.pack(padx=10, pady=10)

main_frame = ctk.CTkFrame(root)
main_frame.pack(padx=10, pady=10, fill="both", expand=True)

table_frame = ctk.CTkFrame(main_frame)
table_frame.pack(fill="both", expand=True)

data_table = ttk.Treeview(table_frame, show="headings")
data_table.pack(fill="both", expand=True, padx=20, pady=10)

style = ttk.Style()
style.configure("Treeview.Heading", font=("Arial", 10, "bold"), anchor="center")
style.configure("Treeview", font=("Arial", 10), rowheight=25)

button_frame = ctk.CTkFrame(root)
button_frame.pack(pady=10)

add_button = ctk.CTkButton(button_frame, text="Добавить запись", command=add_record)
add_button.grid(row=0, column=0, padx=10, pady=5)

edit_button = ctk.CTkButton(button_frame, text="Редактировать запись", command=edit_record)
edit_button.grid(row=0, column=1, padx=10, pady=5)

delete_button = ctk.CTkButton(button_frame, text="Удалить запись", command=delete_record)
delete_button.grid(row=0, column=2, padx=10, pady=5)

export_button = ctk.CTkButton(button_frame, text="Экспорт в Excel Популярных направлений",
                              command=export_popular_routes_to_excel)
export_button.grid(row=0, column=3, padx=10, pady=5)

status_label = ctk.CTkLabel(root, text="", font=("Arial", 12), text_color="palegreen3")
status_label.pack(pady=10)
root.mainloop()
