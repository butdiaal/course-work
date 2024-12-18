import sqlite3
import customtkinter as ctk
from datetime import datetime
from CTkSpinbox import *
import openpyxl
import subprocess
import sys

app = ctk.CTk()
icon_path = "jolly.ico"
app.iconbitmap(icon_path)
app.title("JollyJourney - Туристическая Путевка")
app.after(0, lambda: app.state('zoomed'))
ctk.set_appearance_mode("system")

user_var = ctk.StringVar()
hotel_id = ctk.StringVar()
route_id = ctk.StringVar()
hotel_var = ctk.StringVar()
route_var = ctk.StringVar()
days_var = ctk.StringVar()
sum_var = ctk.StringVar()
hotel_sum = ctk.StringVar()
route_sum = ctk.StringVar()
payment_status_var = ctk.StringVar()

conn = sqlite3.connect('tourist.db')


def open_hotel_window():
    app.withdraw()
    subprocess.run([sys.executable, "hotel.py"])
    restore_main_window()


def open_route_window():
    app.withdraw()
    subprocess.run([sys.executable, "route.py"])
    restore_main_window()


def restore_main_window():
    app.deiconify()
    app.after(0, lambda: app.state('zoomed'))
    app.update_idletasks()


def main():
    if len(sys.argv) > 1:
        user_id = sys.argv[1]
        print(f"Пользователь с ID {user_id} вошел в систему!")
        user_var.set(user_id)
    else:
        print("Ошибка: не передан ID пользователя!")


def take_hotel():
    with open("selected_hotel.txt", "r", encoding="utf-8") as file:
        hotel = file.read().strip()
        print(f"Выбранный отель: {hotel}")
        return hotel


def take_id_hotel():
    with open("hotel_id.txt", "r", encoding="utf-8") as file:
        hotelid = file.read().strip()
    with open("hotel_id.txt", "w", encoding="utf-8") as file:
        file.write("")
    return hotelid


def take_id_route():
    with open("route_id.txt", "r", encoding="utf-8") as file:
        routeid = file.read().strip()
    with open("route_id.txt", "w", encoding="utf-8") as file:
        file.write("")
    return routeid


def take_route_sum():
    with open("route_sum.txt", "r", encoding="utf-8") as file:
        route_sum = file.read().strip()
    with open("route_sum.txt", "w", encoding="utf-8") as file:
        file.write("")
    return route_sum


def take_hotel_sum():
    with open("hotel_sum.txt", "r", encoding="utf-8") as file:
        hotel_sum = file.read().strip()
    with open("hotel_sum.txt", "w", encoding="utf-8") as file:
        file.write("")
    return hotel_sum


def take_datetime():
    with open("datetime.txt", "r", encoding="utf-8") as file:
        datetime = file.read().strip()
    with open("datetime.txt", "w", encoding="utf-8") as file:
        file.write("")
    return datetime


def update_hotel_var():
    hotel = take_hotel()
    if hotel is not None:
        hotel_var.set(hotel)
    hotel_s = take_hotel_sum()
    if hotel_s is not None:
        hotel_sum.set(hotel_s)
    hotelid = take_id_hotel()
    if hotelid is not None:
        hotel_id.set(hotelid)
    total_sum()
    route_var.set("")
    update_route_var()
    update_days_spinbox_state()


def update_route_var():
    routeid = take_id_route()
    route_s = take_route_sum()
    datetime = take_datetime()
    if routeid and route_s and datetime:
        route_id.set(routeid)
        route_sum.set(route_s)
        route_var.set(datetime)
    else:
        route_id.set("")
        route_sum.set("")
        route_var.set("")

    total_sum()
    update_days_spinbox_state()


def on_hotel_button_click():
    open_hotel_window()
    update_hotel_var()


def on_route_button_click():
    if not hotel_var.get():
        update_status_label("Выбор рейса доступен после выбора отеля.", color="coral3")
        return False
    open_route_window()
    update_route_var()


def update_days_var():
    days_var.set(days_spinbox.get())
    total_sum()


def open_payment_window():
    if validate_inputs():
        payment_window = ctk.CTkToplevel(app)
        payment_window.title("JollyJourney - Оплата")
        payment_window.geometry("300x200")
        payment_window.attributes("-topmost", True)

        payment_label = ctk.CTkLabel(payment_window, text=f"Сумма к оплате: {sum_var.get()} руб.", font=("Arial", 14))
        payment_label.pack(pady=20)

        def process_payment():
            update_status_label("Ваша путевка оплачена", color="palegreen3")
            payment_status_var.set("Оплачено")
            payment_window.destroy()
            disable_widgets_after_payment()

        payment_button = ctk.CTkButton(payment_window, text="Оплатить", fg_color='skyblue3', hover_color="skyblue4",
                                       command=process_payment)
        payment_button.pack(padx=20, pady=20, side=ctk.LEFT)

        close_button = ctk.CTkButton(payment_window, text="Назад", fg_color='skyblue3', hover_color="skyblue4",
                                     font=("Arial", 13), command=payment_window.destroy)
        close_button.pack(padx=20, pady=20, side=ctk.LEFT)
    else:
        update_status_label("Пожалуйста, заполните все данные перед оплатой.", color="coral3")


def total_sum():
    try:
        fsum = int(route_sum.get()) if route_sum.get() else 0
        ssum = int(hotel_sum.get()) if hotel_sum.get() else 0
        day = int(days_var.get()) if days_var.get() else 0
        if day > 0:
            total = fsum + (ssum * day)
            sum_var.set(str(total))
        else:
            sum_var.set(str(fsum))
    except ValueError:
        sum_var.set("Ошибка расчета")


def total_sum():
    try:
        fsum = int(route_sum.get()) if route_sum.get() else 0
        ssum = int(hotel_sum.get()) if hotel_sum.get() else 0
        day = int(days_var.get()) if days_var.get() else 1
        total = fsum + (ssum * day)
        sum_var.set(str(total))
    except ValueError:
        sum_var.set("Ошибка расчета")


def disable_widgets_after_payment():
    if payment_status_var.get() == "Оплачено":
        hotel_button.configure(state="disabled")
        route_button.configure(state="disabled")
        days_spinbox.configure(state="disabled")
    else:
        hotel_button.configure(state="normal")
        if hotel_var.get():
            route_button.configure(state="normal")
        else:
            route_button.configure(state="disabled")


def validate_inputs():
    try:
        days = int(days_var.get())
    except ValueError:
        days = 0

    if not hotel_var.get():
        update_status_label("Пожалуйста, выберите отель.", color="coral3")
        return False
    elif not route_var.get():
        update_status_label("Пожалуйста, выберите маршрут.", color="coral3")
        return False
    elif days <= 0:
        update_status_label("Пожалуйста, укажите длительность поездки (целое число больше 0).", color="coral3")
        return False

    return True


def update_status_label(message, color="black", timeout=3000):
    status_label.configure(text=message, text_color=color)
    app.after(timeout, lambda: status_label.configure(text=""))


def update_days_spinbox_state():
    if hotel_var.get() and route_var.get():
        days_spinbox.configure(state="normal")
    else:
        days_spinbox.configure(state="disabled")


def update_sum():
    total_sum()


conn = sqlite3.connect('tourist.db')
cursor = conn.cursor()

strip_frame = ctk.CTkFrame(master=app, fg_color="skyblue3", height=150)
strip_frame.pack(pady=10, padx=30, fill='both', side=ctk.TOP)

label = ctk.CTkLabel(strip_frame, text="Выбор туристической путевки", text_color="white", font=("Arial", 30))
label.place(relx=0.5, rely=0.5, anchor="center")

all_travel_frame = ctk.CTkScrollableFrame(master=app, width=300, height=500)
all_travel_frame.pack(pady=10, padx=30, fill='both', expand=True, side=ctk.LEFT)

frame = ctk.CTkFrame(master=app)
frame.pack(pady=10, padx=30, fill='x', expand=True, side=ctk.TOP)

frame_hotel = ctk.CTkFrame(master=frame)
frame_hotel.pack(pady=10, padx=30, fill='x', side=ctk.TOP, expand=True)

hotel_label = ctk.CTkLabel(frame_hotel, text="Выбранный отель:", font=("Arial", 14))
hotel_label.pack(padx=21, pady=0.5, side=ctk.LEFT)

hotel_button = ctk.CTkButton(frame_hotel, text="Выбрать отель", fg_color='skyblue3', hover_color="skyblue4",
                             command=on_hotel_button_click, font=("Arial", 14))
hotel_button.pack(padx=21, pady=0.5, side=ctk.RIGHT)

hotel_lb = ctk.CTkLabel(frame_hotel, textvariable=hotel_var, font=("Arial", 12))
hotel_lb.pack(padx=21, pady=0.5, side=ctk.TOP)

frame_route = ctk.CTkFrame(master=frame)
frame_route.pack(pady=10, padx=30, fill='x', side=ctk.TOP, expand=True)

route_label = ctk.CTkLabel(frame_route, text="Выбранный рейс:", font=("Arial", 14))
route_label.pack(padx=21, pady=0.5, side=ctk.LEFT)

route_button = ctk.CTkButton(frame_route, text="Выбрать рейс", fg_color='skyblue3', hover_color="skyblue4",
                             command=on_route_button_click, font=("Arial", 14))
route_button.pack(padx=21, pady=0.5, side=ctk.RIGHT)

route_lb = ctk.CTkLabel(frame_route, textvariable=route_var, font=("Arial", 12))
route_lb.pack(padx=21, pady=0.5, side=ctk.TOP)

frame_days = ctk.CTkFrame(master=frame)
frame_days.pack(pady=10, padx=30, fill='x', side=ctk.TOP, expand=True)

days_label = ctk.CTkLabel(frame_days, text="Длительность в днях:", font=("Arial", 14))
days_label.pack(padx=21, pady=0.5, side=ctk.LEFT)

days_spinbox = CTkSpinbox(frame_days, start_value=1, min_value=0, max_value=30, scroll_value=2,
                          font=("Arial", 12), state="disabled",
                          command=lambda e: (update_days_var(), update_sum()))
days_spinbox.pack(padx=40, pady=0.5, side=ctk.RIGHT)

sum_frame = ctk.CTkFrame(master=frame)
sum_frame.pack(pady=10, padx=30, fill='x', side=ctk.TOP, expand=True)

sum_label = ctk.CTkLabel(sum_frame, text="Итоговая сумма:", font=("Arial", 14))
sum_label.pack(padx=21, pady=0.5, side=ctk.LEFT)

sum_lb = ctk.CTkLabel(sum_frame, textvariable=sum_var, font=("Arial", 12))
sum_lb.pack(padx=(21, 90), pady=0.5, side=ctk.RIGHT)

payment_frame = ctk.CTkFrame(master=frame)
payment_frame.pack(pady=10, padx=30, fill='x', side=ctk.TOP, expand=True)

payment_status_label = ctk.CTkLabel(payment_frame, text="Статус оплаты:", font=("Arial", 14))
payment_status_label.pack(padx=21, pady=0.5, side=ctk.LEFT)

status_display = ctk.CTkLabel(payment_frame, textvariable=payment_status_var, font=("Arial", 11))
status_display.pack(padx=(21, 90), pady=0.5, side=ctk.LEFT)

pay_button_main = ctk.CTkButton(payment_frame, text="Оплатить", fg_color="skyblue3", hover_color="skyblue4",
                                font=("Arial", 14), command=open_payment_window)

pay_button_main.pack(padx=21, pady=0.5, side=ctk.RIGHT)

status_label = ctk.CTkLabel(app, text="", font=("Arial", 11))
status_label.pack(pady=5)


def load_user_travels():
    for widget in all_travel_frame.winfo_children():
        widget.destroy()

    user = user_var.get()
    try:
        with sqlite3.connect('tourist.db') as conn:
            cursor.execute(
                '''
                SELECT t.id_tour, h.title_hotel AS hotel_name, r.DT_depature AS route_name, 
                       t.duration_trip, t.total_sum, t.DT_pay
                FROM tour t
                LEFT JOIN hotel h ON t.id_hotel = h.id_hotel
                LEFT JOIN route r ON t.id_route = r.id_route
                WHERE t.id_user = ?
                ORDER BY t.id_tour ASC
                ''',
                (user,)
            )
            tours = cursor.fetchall()
            if tours:
                for idx, (id_tour, hotel_name, route_name, duration, total_sum, dt_pay) in enumerate(tours, start=1):
                    tour_frame = ctk.CTkFrame(master=all_travel_frame, corner_radius=5)
                    tour_frame.pack(pady=5, padx=5, fill="x", expand=True)

                    tour_info = (
                        f"Путевка №{idx} \n"
                        f"Отель: {hotel_name} \n"
                        f"Рейс: {route_name} \n"
                        f"Длительность: {duration} дней \n"
                        f"Итоговая сумма: {total_sum} руб. \n"
                        f"Дата покупки: {dt_pay}"
                    )
                    tour_label = ctk.CTkLabel(master=tour_frame, text=tour_info, font=("Arial", 12), anchor="center")
                    tour_label.pack(padx=10, pady=10, fill="x")
            else:
                empty_label = ctk.CTkLabel(
                    master=all_travel_frame,
                    text="У вас пока нет сохраненных путевок.",
                    font=("Arial", 14),
                    text_color="gray"
                )
                empty_label.pack(pady=20, padx=20)

    except sqlite3.Error as e:
        print(f"Ошибка загрузки путевок: {e}")


def get_all():
    hotel = hotel_var.get()
    route = route_var.get()
    days = days_var.get()
    summa = sum_var.get()
    payment = payment_status_var.get()

    if hotel == "" and route == "" and days == "":
        update_status_label("Пожалуйста, выберите отель, рейс и длительность поездки.", color="coral3")
    elif hotel == "" and route == "":
        update_status_label("Пожалуйста, выберите отель и рейс.", color="coral3")
    elif hotel == "" and days == "":
        update_status_label("Пожалуйста, выберите отель и длительность поездки.", color="coral3")
    elif route == "" and days == "":
        update_status_label("Пожалуйста, выберите рейс и длительность поездки.", color="coral3")
    elif hotel == "":
        update_status_label("Пожалуйста, выберите отель.", color="coral3")
    elif route == "":
        update_status_label("Пожалуйста, выберите рейс.", color="coral3")
    elif days == "":
        update_status_label("Пожалуйста, выберите длительность поездки.", color="coral3")
    elif payment == "Не оплачено":
        update_status_label("Пожалуйста, оплатите поездку.", color="coral3")
    else:
        update_status_label("Все данные успешно выбраны", color="palegreen3")
        with open("selected_hotel.txt", "w", encoding="utf-8") as file:
            file.write("")
        load_user_travels()


def database():
    hotel = hotel_id.get()
    route = route_id.get()
    duration_trip = days_var.get()
    total_sum = sum_var.get()
    user = user_var.get()
    dt_pay = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not hotel or not route or not duration_trip or not total_sum or not user:
        print("Не возможно сохранить. Проверьте данные!")
        return

    try:
        with sqlite3.connect('tourist.db') as conn:
            cursor = conn.cursor()
            cursor.execute(
                '''
                INSERT INTO tour (id_hotel, id_route, duration_trip, total_sum, id_user, DT_pay)
                VALUES (?, ?, ?, ?, ?, ?)
                ''',
                (hotel, route, duration_trip, total_sum, user, dt_pay)
            )
            conn.commit()
            print("Данные успешно сохранены в базу!")
    except sqlite3.OperationalError as e:
        print(f"Ошибка базы данных: {e}")


def export_to_excel(data, filename="tours.xlsx"):
    hotel = hotel_id.get()
    route = route_id.get()
    duration_trip = days_var.get()
    total_sum = sum_var.get()
    user = user_var.get()

    if not hotel or not route or not duration_trip or not total_sum or not user:
        print("Не возможно сохранить. Проверьте данные!")
        return
    try:
        try:
            workbook = openpyxl.load_workbook(filename)
            sheet = workbook.active
        except FileNotFoundError:
            workbook = openpyxl.Workbook()
            sheet = workbook.active
            sheet.append(["Отель", "Рейс", "Длительность (дни)", "Итоговая сумма", "ID пользователя"])

        for row in data:
            sheet.append(row)

        workbook.save(filename)
        print(f"Данные успешно экспортированы в файл {filename}")
    except Exception as e:
        print(f"Ошибка при экспорте в Excel: {e}")


def reset_frame():
    hotel_var.set("")
    route_var.set("")
    days_spinbox.set(0)
    sum_var.set("")
    payment_status_var.set("Не оплачено")
    update_route_var()
    update_hotel_var()
    update_days_var()


def all():
    payment = payment_status_var.get()
    if payment == 'Оплачено':
        get_all()
        database()
        reset_frame()
        app.update()
        load_user_travels()
        hotel_button.configure(state="enabled")
        route_button.configure(state="enabled")
        days_spinbox.configure(state="enabled")
    else:
        get_all()


if __name__ == "__main__":
    main()
    load_user_travels()
    payment_status_var.set("Не оплачено")
    submit_button = ctk.CTkButton(app, text="Подтвердить сохранение", fg_color='skyblue3',
                                  hover_color="skyblue4", width=200, command=all)
    submit_button.pack(pady=20, side=ctk.BOTTOM)
    app.mainloop()
    conn.close()
