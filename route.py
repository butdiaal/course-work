import sqlite3
import customtkinter as ctk
from ctkdlib import *
from datetime import datetime, timedelta

app = ctk.CTk()
icon_path = "jolly.ico"
app.iconbitmap(icon_path)
app.title("JollyJourney - Туристическая путевка")
app.after(0, lambda: app.state('zoomed'))
ctk.set_appearance_mode("system")

conn = sqlite3.connect("tourist.db", check_same_thread=False)
cursor = conn.cursor()

hotel_var = ctk.StringVar()
date_var = ctk.StringVar()
time_var = ctk.StringVar()
sdate_var = ctk.StringVar()
stime_var = ctk.StringVar()
distance_var = ctk.StringVar()
air_var = ctk.StringVar()
company_var = ctk.StringVar()
summa_var = ctk.StringVar()
tot_time = ctk.StringVar()
id_route = ctk.StringVar()


def get_airport():
    cursor.execute("SELECT title_airport FROM airport")
    conn.commit()
    return [row[0] for row in cursor.fetchall()]


def get_company(airport):
    cursor.execute('''
        SELECT company FROM airport WHERE title_airport = ?''', (airport,))
    conn.commit()
    return [row[0] for row in cursor.fetchall()]


def update_air_combobox():
    selected_airport = air_var.get()
    companies = get_company(selected_airport)
    company_var.set(companies)

    air_combobox.configure(values=get_airport())
    company_label.configure(text=company_var)
    summa_var.set("")
    if date_var.get() != "" and time_var.get() != "":
        get_air_hotel()
        get_summa()


def get_air_hotel():
    with open("selected_hotel.txt", "r", encoding="utf-8") as file:
        hotel_var.set(file.read().strip())
    hotel = hotel_var.get()

    cursor.execute('SELECT id_city FROM hotel WHERE title_hotel = ?', (hotel,))
    hotel_id = [row[0] for row in cursor.fetchall()]

    airports = air_var.get()
    cursor.execute("SELECT id_air FROM airport WHERE title_airport = ?", (airports,))
    airport_id = [row[0] for row in cursor.fetchall()]

    if not airport_id or not hotel_id:
        print("Нет данных для аэропорта или отеля.")
        sdate_var.set("Ошибка расчета")
        stime_var.set("Ошибка расчета")
        return None, None, None

    cursor.execute('SELECT id_distance FROM distance WHERE id_airport = ? AND id_city = ?', (airport_id[0], hotel_id[0]))
    distance = cursor.fetchone()
    distance_var.set(distance[0] if distance else "0")

    cursor.execute('SELECT time FROM distance WHERE id_airport = ? AND id_city = ?', (airport_id[0], hotel_id[0]))
    datetime_result = cursor.fetchone()

    if not datetime_result:
        sdate_var.set("Ошибка расчета")
        stime_var.set("Ошибка расчета")
        print("Нет данных о времени между аэропортом и городом.")
        return None, None, None
    conn.commit()
    travel_time = datetime_result[0]

    hours, minutes = map(int, travel_time.split(":"))

    current_time = time_var.get()  # Ожидается в формате "HH:MM"
    current_date = date_var.get()  # Ожидается в формате "YYYY-MM-DD"

    if not current_time or not current_date:
        print("Дата или время вылета не выбраны.")
        sdate_var.set("Ошибка расчета")
        stime_var.set("Ошибка расчета")
        return None, None, None

    current_hours, current_minutes = map(int, current_time.split(":"))

    total_minutes = current_minutes + minutes
    total_hours = current_hours + hours + total_minutes // 60
    final_minutes = total_minutes % 60
    final_hours = total_hours % 24

    if total_hours >= 24:
        current_date_obj = datetime.strptime(current_date, "%Y-%m-%d")
        updated_date_obj = current_date_obj + timedelta(days=1)
        updated_date = updated_date_obj.strftime("%Y-%m-%d")
    else:
        updated_date = current_date

    stime_var.set(f"{final_hours:02}:{final_minutes:02}")
    sdate_var.set(updated_date)

    sdate_label.configure(text=sdate_var.get())
    stime_label.configure(text=stime_var.get())

    print(f"Обновлено: Дата прибытия: {updated_date}, Время прибытия: {final_hours:02}:{final_minutes:02}")
    get_summa()
    return updated_date, f"{final_hours:02}:{final_minutes:02}", travel_time


def reset_arrival_datetime():
    sdate_var.set("")
    stime_var.set("")
    summa_var.set("")


def create_calendar_button(master, date_var):
    def open_calendar():
        calendar_window = ctk.CTkToplevel(app)
        calendar_window.title("Выбор даты")
        calendar_window.attributes("-topmost", True)

        def select_date(date):
            date_var.set(f"{date[2]}-{date[1]:02d}-{date[0]:02d}")
            selected_date = f"{date[2]}-{date[1]:02d}-{date[0]:02d}"
            if datetime.strptime(selected_date, "%Y-%m-%d").date() < datetime.now().date():                     
                update_status_label("Нельзя выбрать прошедшую дату.", color="coral3")
            else:
                date_var.set(selected_date)
                time_var.set("")
                reset_arrival_datetime()
                calendar_window.destroy()

        calendar = CTkCalendar(calendar_window, header_color='skyblue3', hover_color='skyblue3',
            hover='skyblue3', select_color='skyblue3', command=select_date)
        calendar.pack(fill="both", expand=True)

    return open_calendar


def get_summa():
    try:
        with open("selected_hotel.txt", "r", encoding="utf-8") as file:
            hotel_var.set(file.read().strip())
        hotel = hotel_var.get()

        cursor.execute('SELECT id_city FROM hotel WHERE title_hotel = ?', (hotel,))
        hotel_id = cursor.fetchone()

        airports = air_var.get()
        cursor.execute("SELECT id_air FROM airport WHERE title_airport = ?", (airports,))
        airport_id = cursor.fetchone()

        if not airport_id or not hotel_id:
            print("Нет данных для аэропорта или отеля.")
            summa_var.set("Ошибка расчета")
            return

        cursor.execute("SELECT sum_km FROM airport WHERE title_airport = ?", (airports,))
        sum_km = cursor.fetchone()

        cursor.execute("SELECT sum_km FROM airport WHERE title_airport = ?", (airports,))
        sum_km = cursor.fetchone()

        cursor.execute(
            'SELECT dist_km FROM distance WHERE id_airport = ? AND id_city = ?',
            (airport_id[0], hotel_id[0])
        )
        dist_km = cursor.fetchone()

        if not dist_km or not sum_km:
            print("Нет данных о стоимости или расстоянии.")
            summa_var.set("Ошибка расчета")
            return

        total_sum = dist_km[0] * sum_km[0]
        summa_var.set(total_sum)

        sum_label.configure(text=summa_var.get())

    except Exception as e:
        print(f"Ошибка: {e}")
        summa_var.set("Ошибка расчета")


def update_time_var(*args):
    try:
        selected_date = datetime.strptime(date_var.get(), "%Y-%m-%d")
        selected_time = datetime.strptime(time_var.get(), "%H:%M").time()
        selected_datetime = datetime.combine(selected_date, selected_time)

        if selected_datetime < datetime.now():
            time_var.set("")
            update_status_label("Нельзя выбрать прошедшую дату.", color="coral3")
        else:
            reset_arrival_datetime()
            get_air_hotel()
    except ValueError:
        pass


def on_date_change(*args):
    time_var.set("")
    reset_arrival_datetime()


def update_status_label(message, color="black", timeout=3000):
    status_label.configure(text=message, text_color=color)
    app.after(timeout, lambda: status_label.configure(text=""))

date_var.trace_add("write", on_date_change)
time_var.trace_add("write", update_time_var)

strip_frame = ctk.CTkFrame(master=app, fg_color="skyblue3", height=60)
strip_frame.pack(fill="both", pady=(0, 10))

label = ctk.CTkLabel(strip_frame, text="Выбор рейса", font=("Arial", 30))
label.place(relx=0.5, rely=0.5, anchor="center")

airport_frame = ctk.CTkFrame(app)
airport_frame.pack(padx=240, pady=20, fill='both', side=ctk.TOP)

air_frame = ctk.CTkFrame(airport_frame)
air_frame.pack(padx=20, pady=10, fill='both', side=ctk.LEFT)

name_air_label = ctk.CTkLabel(air_frame, text="Название аэропорта:", font=("Arial", 14))
name_air_label.pack(padx=10, pady=10, side=ctk.LEFT)

air_combobox = ctk.CTkComboBox(air_frame, variable=air_var, values=get_airport(),
                               command=lambda e: update_air_combobox(), state="readonly", font=("Arial", 12))
air_combobox.pack(padx=15, pady=10)

com_frame = ctk.CTkFrame(airport_frame)
com_frame.pack(padx=20, pady=10, side=ctk.RIGHT)

name_company_label = ctk.CTkLabel(com_frame, text="Название компании:", font=("Arial", 14))
name_company_label.pack(pady=10, side=ctk.LEFT)

company_label = ctk.CTkLabel(com_frame, textvariable=company_var, width=200, font=("Arial", 12))
company_label.pack(pady=10)

frame = ctk.CTkFrame(app)
frame.pack(padx=240, pady=10, fill='both', expand=True)

datetime_frame = ctk.CTkFrame(frame)
datetime_frame.pack(padx=20, pady=10, fill='x', side=ctk.TOP)

dt_label = ctk.CTkLabel(datetime_frame, text='Дата и время отлета', font=("Arial", 16, "bold"))
dt_label.pack(pady=10, side=ctk.TOP)

controls_frame = ctk.CTkFrame(datetime_frame)
controls_frame.pack(pady=10, fill='x')

date_button = ctk.CTkButton(
    controls_frame,
    fg_color='skyblue3',
    hover_color="skyblue4",
    text="Выбрать дату",
    command=create_calendar_button(datetime_frame, date_var),
    font=("Arial", 14))
date_button.pack(pady=10, side=ctk.LEFT, padx=(10, 5))

date_label = ctk.CTkLabel(controls_frame, textvariable=date_var, font=("Arial", 12))
date_label.pack(pady=10, side=ctk.LEFT, padx=(10, 5))

times = [f"{hour:02d}:00" for hour in range(0, 24, 4)]
time_combobox = ctk.CTkComboBox(controls_frame, values=times, variable=time_var, state="readonly",
                                width=120, font=("Arial", 12))
time_combobox.pack(pady=10, side=ctk.RIGHT, padx=(5, 10))

sdatetime_frame = ctk.CTkFrame(frame)
sdatetime_frame.pack(padx=20, pady=10, fill='x', side=ctk.BOTTOM)

sdt_label = ctk.CTkLabel(sdatetime_frame, text='Дата и время прилета', font=("Arial", 16, "bold"))
sdt_label.pack(pady=10, side=ctk.TOP)

scontrols_frame = ctk.CTkFrame(sdatetime_frame)
scontrols_frame.pack(pady=10, fill='x')

sdate_label = ctk.CTkLabel(scontrols_frame, textvariable=sdate_var, font=("Arial", 12))
sdate_label.pack(pady=10, side=ctk.LEFT, padx=(165, 5))

stime_label = ctk.CTkLabel(scontrols_frame, textvariable=stime_var, font=("Arial", 12))
stime_label.pack(pady=10, side=ctk.RIGHT, padx=(5, 85))

sum_label_frame = ctk.CTkFrame(app)
sum_label_frame.pack(padx=240, pady=10, fill='both', side=ctk.TOP)

sum_label_text = ctk.CTkLabel(sum_label_frame, text="Итоговая сумма:", font=("Arial", 14))
sum_label_text.pack(padx=50, pady=10, side=ctk.LEFT)

sum_label = ctk.CTkLabel(sum_label_frame, textvariable=summa_var, font=("Arial", 12))
sum_label.pack(padx=5, pady=10, side=ctk.LEFT)

status_label = ctk.CTkLabel(app, text="", font=("Arial", 11))
status_label.pack(pady=5)


def database():
    try:
        departure_dt = f"{date_var.get()} {time_var.get()}"
        arrival_dt = f"{sdate_var.get()} {stime_var.get()}"
        route_distance = int(distance_var.get())
        route_sum = int(float(summa_var.get()))

        if route_distance <= 0 or route_sum <= 0:
            raise ValueError("Расстояние и сумма должны быть положительными числами.")

        with conn:
            route_exists = conn.execute("""
                SELECT COUNT(*) FROM route WHERE DT_depature = ? AND DT_arrival = ? AND distance = ? AND sum = ?
            """, (departure_dt, arrival_dt, route_distance, route_sum)).fetchone()[0]

            if route_exists:
                print("Этот рейс уже существует. Не добавляем в базу данных.")
                return

            conn.execute("""
                INSERT INTO route (DT_depature, DT_arrival, distance, sum)
                VALUES (?, ?, ?, ?)
            """, (departure_dt, arrival_dt, route_distance, route_sum))

    except Exception as e:
        print(e)


def get_all():
    date = date_var.get()
    time = time_var.get()
    sdate = sdate_var.get()
    stime = stime_var.get()
    air = air_var.get()
    summa = summa_var.get()
    if not date and not time and not air:
        update_status_label("Пожалуйста, выберите дату, время и аэропорт.", color="coral3")
        try:
            departure_datetime = datetime.strptime(f"{sdate} {stime}", "%Y-%m-%d %H:%M")
            if departure_datetime < datetime.now():
                update_status_label("Дата и время прилета не могут быть в прошлом.", color="coral3")
                return
        except ValueError as e:
            print(f"Ошибка: {e}")
            return

        if not summa or summa == "Ошибка расчета":
            update_status_label("Сумма не рассчитана.", color="coral3")
            return
    elif not date and not time:
        update_status_label("Пожалуйста, выберите дату и время.", color="coral3")
    elif not date and not air:
        update_status_label("Пожалуйста, выберите дату и аэропорт.", color="coral3")
    elif not time and not air:
        update_status_label("Пожалуйста, выберите время и аэропорт.", color="coral3")
    elif not date:
        update_status_label("Пожалуйста, выберите дату.", color="coral3")
    elif not time:
        update_status_label("Пожалуйста, выберите время.", color="coral3")
    elif not air:
        update_status_label("Пожалуйста, выберите аэропорт.", color="coral3")
    else:
        update_status_label("Все данные успешно выбраны", color="palegreen3")
        app.after(1000, app.destroy)


def save_route():
    try:
        route_distance = distance_var.get()
        if not route_distance or not route_distance.isdigit():
            raise ValueError("Расстояние не указано или неверно.")
        route_distance = int(route_distance)

        route_sum = int(float(summa_var.get()))
        departure_dt = f"{date_var.get()} {time_var.get()}"
        arrival_dt = f"{sdate_var.get()} {stime_var.get()}"

        cursor.execute(
            "SELECT id_route FROM route WHERE DT_depature = ? AND DT_arrival = ? AND distance = ? AND sum = ?",
            (departure_dt, arrival_dt, route_distance, route_sum)
        )
        id = cursor.fetchone()

        if id is not None:
            id_route.set(id[0])
    except ValueError as e:
        print(f"Ошибка сохранения маршрута: {e}")


def save_datetime_sum():
    try:
        departure_dt = f"{date_var.get()} {time_var.get()}"
        arrival_dt = f"{sdate_var.get()} {stime_var.get()}"
        with open("datetime.txt", "w", encoding="utf-8") as file:
            file.write(f'{departure_dt} - {arrival_dt}')

        route_sum = int(float(summa_var.get()))
        with open("route_sum.txt", "w", encoding="utf-8") as file:
            file.write(str(route_sum))

        id = id_route.get()
        with open("route_id.txt", "w", encoding="utf-8") as file:
            file.write(str(id))
    except ValueError as e:
        print(f"Ошибка сохранения маршрута: {e}")


def button_back():
    app.after(1000, app.destroy)


def all():
    get_all()
    database()
    save_route()
    save_datetime_sum()

if __name__ == '__main__':
    buttons_frame = ctk.CTkFrame(app)
    buttons_frame.pack(side=ctk.TOP, pady=20)
    back_button = ctk.CTkButton(buttons_frame, text="Назад", fg_color='skyblue3',
                                hover_color="skyblue4", width=200, command=button_back)
    back_button.pack(side="left", padx=10)
    submit_button = ctk.CTkButton(buttons_frame, text="Подтвердить сохранение", fg_color='skyblue3',
                                  hover_color="skyblue4", width=200, command=all)
    submit_button.pack(side="left", padx=10)
    app.mainloop()