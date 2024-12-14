import sqlite3
import customtkinter as ctk
import os
import re


def open_tour_window(user_id):
    try:
        os.system(f"python tour.py {user_id}")
        print("ID пользователя успешно передан")
    except OSError as e:
        print(f"Ошибка при запуске скрипта: {e}")


def open_admin_window():
    try:
        os.system("python admin.py")
    except OSError as e:
        print(f"Ошибка при запуске скрипта: {e}")


def db_connection():
    conn = sqlite3.connect('tourist.db')
    return conn


def are_fields_filled(entries):
    for entry in entries:
        if entry.get() == "":
            return False
    return True


def toggle_password_visibility(entry, var):
    entry.configure(show="" if var.get() else "*")


def validate_login_password(login, password):
    if not re.match(r"^[a-zA-Z0-9]+$", login):
        return "Логин должен содержать только английские буквы и цифры"
    elif not re.match(r"^[a-zA-Z0-9]+$", password):
        return "Пароль должен содержать только английские буквы и цифры"
    elif not len(password) >= 6:
        return "Пароль должен состоять из минимум 6 символов"
    return None


def validate_name_fields(surname, name, middlename):
    for field in [surname, name, middlename]:
        print(f"Проверка поля: {field}")
        if not re.match(r"^[А-Яа-яё]+$", field):
            return "ФИО должно содержать русский алфавит"
    return None


def validate_phone(phone):
    if not re.match(r"^\+7\d{10}$", phone):
        return "Телефон должен содержать +7 и 10 цифр"
    return None


def validate_email(email):
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z]+\.(com|ru)$", email):
        return "Введите корректный email, пример: user@gmail.com"
    return None


def display_status(label, text, color, duration=3000):
    if isinstance(label, ctk.CTkLabel):  # Проверка, что это виджет
        label.configure(text=text, text_color=color)
        if duration:
            app.after(duration, lambda: label.configure(text=""))
    else:
        print("Ошибка: передан неверный объект в display_status")


def register_user():
    entries = [entry_surname, entry_name, entry_login, entry_password, entry_phone, entry_email]

    if not are_fields_filled(entries):
        display_status(registration_status, "Пожалуйста, заполните все обязательные поля", "coral3")
        return

    surname = entry_surname.get()
    name = entry_name.get()
    middlename = entry_middlename.get() if entry_middlename.get() else "Отсутствует"
    login = entry_login.get()
    password = entry_password.get()
    phone = entry_phone.get()
    email = entry_email.get()

    # Валидация
    errors = (
        validate_name_fields(surname, name, middlename)
        or validate_login_password(login, password)
        or validate_phone(phone)
        or validate_email(email)
    )
    if errors:
        display_status(registration_status, errors, "coral3")
        return

    print("Попытка регистрации:", (surname, name, middlename, login, password, phone, email))
    try:
        conn = db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO app_user (surname, name, middlename, login, password, phone_number, email) 
            VALUES (?, ?, ?, ?, ?, ?, ?)''',
                       (surname, name, middlename, login, password, phone, email))
        conn.commit()
        conn.close()
        display_status(registration_status, "Регистрация успешна", "palegreen3")
        app.after(1000, show_login_frame)
        reset_frame()
    except sqlite3.IntegrityError as e:
        print("Ошибка интеграции:", e)
        display_status(registration_status, "Логин или телефон уже заняты", "coral3")
    except Exception as e:
        print("Общая ошибка:", e)
        display_status(registration_status, "Не удалось зарегистрироваться. Попробуйте позже", "coral3")


def login_user():
    entries = [entry_login_login, entry_password_login]

    if not are_fields_filled(entries):
        display_status(login_status, "Пожалуйста, заполните все поля", "coral3")
        return

    login = entry_login_login.get()
    password = entry_password_login.get()

    conn = db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM app_user WHERE login = ? AND password = ?''',
                   (login, password))
    user = cursor.fetchone()
    cursor.execute('''
            SELECT role FROM app_user WHERE login = ? AND password = ?''',
                   (login, password))
    role = cursor.fetchone()
    conn.close()

    if user:
        display_status(login_status, "Вход успешен", "palegreen3")
        user_id = user[0]
        role_user = role[0]
        if role_user == 'Админ':
            app.after(1000, lambda: [app.destroy(), open_admin_window()])
        elif role_user == 'Пользователь':
            app.after(1000, lambda: [app.destroy(), open_tour_window(user_id)])
        else:
            pass
    else:
        display_status(login_status, "Неверный логин или пароль", "coral3")


def show_login_frame():
    frame_registration.pack_forget()
    frame_login.pack(pady=20)


def show_registration_frame():
    frame_login.pack_forget()
    frame_registration.pack(pady=20)


def ensure_phone_prefix(event):
    if entry_phone.get() == "" or not entry_phone.get().startswith("+7"):
        entry_phone.delete(0, "end")
        entry_phone.insert(0, "+7")


app = ctk.CTk()
icon_path = "jolly.ico"
app.iconbitmap(icon_path)
app.title("JollyJourney - Вход/Регистрация")
app.geometry("400x600")
ctk.set_appearance_mode("system")


frame_login = ctk.CTkFrame(app)
ctk.CTkLabel(frame_login, text="Вход", font=("Arial", 15)).pack(pady=15)
entry_login_login = ctk.CTkEntry(frame_login, placeholder_text="Логин", font=("Arial", 14))
entry_login_login.pack(pady=5)
entry_password_login = ctk.CTkEntry(frame_login, placeholder_text="Пароль", show="*", font=("Arial", 14))
entry_password_login.pack(pady=5)

show_password_var_login = ctk.BooleanVar(value=False)
ctk.CTkCheckBox(frame_login, text="Показать пароль", variable=show_password_var_login,
                fg_color='skyblue3', hover_color="skyblue4", command=lambda:
                toggle_password_visibility(entry_password_login, show_password_var_login)).pack()

ctk.CTkButton(frame_login, text="Войти", fg_color='skyblue3', hover_color="skyblue4", command=login_user,
              font=("Arial", 14)).pack(pady=10)

login_status = ctk.CTkLabel(frame_login, text="", font=("Arial", 11))
login_status.pack(pady=5)

ctk.CTkButton(frame_login, text="           Зарегистрироваться           ", fg_color='skyblue3',
              hover_color="skyblue4", command=show_registration_frame, font=("Arial", 15)).pack(pady=10)

frame_registration = ctk.CTkFrame(app)
ctk.CTkLabel(frame_registration, text="Регистрация", font=("Arial", 15)).pack(pady=10)
entry_surname = ctk.CTkEntry(frame_registration, placeholder_text="Фамилия", font=("Arial", 14))
entry_surname.pack(pady=5)
entry_name = ctk.CTkEntry(frame_registration, placeholder_text="Имя", font=("Arial", 14))
entry_name.pack(pady=5)
entry_middlename = ctk.CTkEntry(frame_registration, placeholder_text="Отчество", font=("Arial", 14))
entry_middlename.pack(pady=5)
entry_login = ctk.CTkEntry(frame_registration, placeholder_text="Логин", font=("Arial", 14))
entry_login.pack(pady=5)
entry_password = ctk.CTkEntry(frame_registration, placeholder_text="Пароль", show="*", font=("Arial", 14))
entry_password.pack(pady=5)

entry_phone = ctk.CTkEntry(frame_registration, placeholder_text="Телефон", font=("Arial", 14))
entry_phone.pack(pady=5)
entry_phone.bind("<KeyRelease>", ensure_phone_prefix)

entry_email = ctk.CTkEntry(frame_registration, placeholder_text="Email", font=("Arial", 14))
entry_email.pack(pady=5)

show_password_var_reg = ctk.BooleanVar(value=False)
ctk.CTkCheckBox(frame_registration, text="Показать пароль", variable=show_password_var_reg,
                fg_color='skyblue3', hover_color="skyblue4",
                command=lambda: toggle_password_visibility(entry_password, show_password_var_reg)).pack()

ctk.CTkButton(frame_registration, text="Зарегистрироваться", fg_color='skyblue3', hover_color="skyblue4",
              font=("Arial", 14), command=register_user).pack(pady=10)

registration_status = ctk.CTkLabel(frame_registration, text="", font=("Arial", 11))
registration_status.pack(pady=5)

ctk.CTkButton(frame_registration, text="Уже есть аккаунт? Войдите", fg_color='skyblue3', hover_color="skyblue4",
              font=("Arial", 14), command=show_login_frame).pack(pady=10)

show_login_frame()


def reset_frame():
    entry_surname.set("")
    entry_name.set("")
    entry_middlename.set("")
    entry_login.set("")
    entry_password.set("")
    entry_phone.set("")
    entry_email.set("")

