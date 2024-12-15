import customtkinter as ctk
import sqlite3

app = ctk.CTk()
icon_path = "jolly.ico"
app.iconbitmap(icon_path)
app.title("JollyJourney - Туристическая Путевка")
app.after(0, lambda: app.state('zoomed'))
ctk.set_appearance_mode("System")

strip_frame = ctk.CTkFrame(master=app, fg_color="skyblue3", height=110)
strip_frame.pack(pady=10, padx=30, fill='both', side=ctk.TOP)

label = ctk.CTkLabel(strip_frame, text="Выбор отеля", text_color='white', font=(0, 30))
label.place(relx=0.5, rely=0.5, anchor="center")

conn = sqlite3.connect('tourist.db')
cursor = conn.cursor()


def get_countries():
    cursor.execute('SELECT title_country FROM country')
    return [row[0] for row in cursor.fetchall()]


def get_cities(country):
    cursor.execute(
        'SELECT title_city FROM city WHERE id_country = (SELECT id_country FROM country WHERE title_country = ?)',
        (country,))
    return [row[0] for row in cursor.fetchall()]


def get_hotels(city):
    cursor.execute(
        "SELECT title_hotel, rating, sum_in_day FROM hotel WHERE id_city = (SELECT id_city FROM city WHERE title_city "
        "= ?)",
        (city,))
    return cursor.fetchall()


def get_hotel(city):
    cursor.execute(
        "SELECT title_hotel FROM hotel WHERE id_city = (SELECT id_city FROM city WHERE title_city = ?)",
        (city,))
    return [row[0] for row in cursor.fetchall()]


def update_table():
    selected_city = city_var.get()
    hotel_data = get_hotels(selected_city)

    for widget in frame.winfo_children():
        widget.destroy()

    headers = ['                           Название отеля                         ', 'Рейтинг                         ',
               'Стоимость за ночь']
    for col_index, header in enumerate(headers):
        label = ctk.CTkLabel(master=frame, text=header, anchor='center', font=("Arial", 14))
        label.grid(row=0, column=col_index, padx=10, pady=5)

    for row_index, hotel in enumerate(hotel_data):
        for col_index, value in enumerate(hotel):
            label = ctk.CTkLabel(master=frame, text=value, anchor='center', font=("Arial", 12))
            label.grid(row=row_index + 1, column=col_index, padx=10, pady=5)

    hotel_titles = [hotel[0] for hotel in hotel_data]
    hotel_var.set("")
    hotel_combobox['values'] = hotel_titles


def update_city_combobox():
    selected_country = country_var.get()
    city_combobox.configure(values=get_cities(selected_country))


def update_hotel_combobox():
    selected_city = city_var.get()
    hotel_combobox.configure(values=get_hotel(selected_city))


def combined_update():
    update_table()
    update_hotel_combobox()


def update_city_combobox():
    selected_country = country_var.get()
    if selected_country:
        cities = get_cities(selected_country)
        city_var.set("")
        city_combobox.configure(values=cities)
    else:
        city_var.set("")
        city_combobox.configure(values=[])


def update_status_label(message, color="black", timeout=3000):
    status_label.configure(text=message, text_color=color)
    app.after(timeout, lambda: status_label.configure(text=""))


country_var = ctk.StringVar()
city_var = ctk.StringVar()
hotel_var = ctk.StringVar()
sum_var = ctk.StringVar()
id_hotel = ctk.StringVar()


def on_country_change(*args):
    combined_update()
    update_city_combobox()

country_var.trace_add("write", on_country_change)

total_frame = ctk.CTkFrame(master=app)
total_frame.pack(pady=20, padx=20, fill='both', side=ctk.LEFT)

country_frame = ctk.CTkFrame(total_frame)
country_frame.pack(pady=20, padx=20, fill='both', side=ctk.LEFT)

country_label = ctk.CTkLabel(country_frame, text="Выберите страну:", font=("Arial", 12))
country_label.pack(pady=10)

country_combobox = ctk.CTkComboBox(country_frame, variable=country_var, values=get_countries(),
                                   command=lambda e: update_city_combobox(), state="readonly", font=("Arial", 12))
country_combobox.pack(pady=10)

city_frame = ctk.CTkFrame(total_frame)
city_frame.pack(pady=20, padx=20, fill='both', side=ctk.RIGHT)

city_label = ctk.CTkLabel(city_frame, text="Выберите город:", font=("Arial", 12))
city_label.pack(pady=10)

city_combobox = ctk.CTkComboBox(city_frame, variable=city_var, values=[], command=lambda e: combined_update(),
                                state="readonly", font=("Arial", 12))
city_combobox.pack(pady=10)

update_city_combobox()

hotel_frame = ctk.CTkFrame(master=app, width=300, height=200)
hotel_frame.pack(pady=20, padx=20, fill='both', expand=True)

frame = ctk.CTkFrame(hotel_frame)
frame.pack(pady=20, padx=20, fill='both', expand=True, side=ctk.LEFT)

hotel_label = ctk.CTkLabel(hotel_frame, text="Выберите отель:", font=("Arial", 12))
hotel_label.pack(pady=10)

hotel_combobox = ctk.CTkComboBox(hotel_frame, variable=hotel_var, values=[], state="readonly", font=("Arial", 12))
hotel_combobox.pack(pady=10)

status_label = ctk.CTkLabel(app, text="", font=("Arial", 11))
status_label.pack(pady=5)

update_table()


def get_all():
    country = country_var.get()
    city = city_var.get()
    hotel = hotel_var.get()

    if not country and not city and not hotel:
        update_status_label("Пожалуйста, выберите страну, город и отель.", color="coral3")
    elif not city and not hotel:
        update_status_label("Пожалуйста, выберите город и отель.", color="coral3")
    elif not hotel:
        update_status_label("Пожалуйста, выберите отель.", color="coral3")
    else:
        update_status_label("Все данные успешно выбраны", color="palegreen3")
        app.after(1000, app.destroy)


def save_hotel_selection():
    hotel = hotel_var.get()
    with open("selected_hotel.txt", "w", encoding="utf-8") as file:
        file.write(hotel)


def save_sum_hotel():
    hotel = hotel_var.get()
    if not hotel:
        update_status_label("Пожалуйста, выберите отель.", color="coral3")
        return

    cursor.execute("SELECT sum_in_day FROM hotel WHERE title_hotel = ?", (hotel,))
    sum = cursor.fetchone()
    if sum:
        sum_var.set(sum[0])
        with open("hotel_sum.txt", "w", encoding="utf-8") as file:
            file.write(str(sum[0]))
    else:
        update_status_label(f"Сумма за отель '{hotel}' не найдена.", color="coral3")


def save_id_hotel():
    hotel = hotel_var.get()
    cursor.execute(
        "SELECT id_hotel FROM hotel WHERE title_hotel = ?",
        (hotel,))
    id = cursor.fetchone()
    id_hotel.set(id[0])
    hotel_id = str(id_hotel.get())
    with open("hotel_id.txt", "w", encoding="utf-8") as file:
        file.write(hotel_id)


def button_back():
    app.after(1000, app.destroy)


def all():
    get_all()
    save_hotel_selection()
    save_sum_hotel()
    save_id_hotel()

if __name__ == '__main__':
    buttons_frame = ctk.CTkFrame(app)
    buttons_frame.pack(side="bottom", pady=20)
    back_button = ctk.CTkButton(buttons_frame, text="Назад", fg_color='skyblue3',
                                hover_color="skyblue4", width=200, command=button_back)
    back_button.pack(side="left", padx=10)
    submit_button = ctk.CTkButton(buttons_frame, text="Подтвердить сохранение", fg_color='skyblue3',
                                hover_color="skyblue4", width=200, command=all)
    submit_button.pack(side="left", padx=10)
    app.mainloop()