from registration import *
import sqlite3

if __name__ == "__main__":
    app.mainloop()

conn = sqlite3.connect("tourist.db")
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS "app_user" (
        "id_user"	INTEGER,
        "surname"	TEXT,
        "name"	TEXT,
        "middlename"	TEXT,
        "login"	TEXT NOT NULL UNIQUE,
        "password"	TEXT NOT NULL,
        "phone_number"	TEXT UNIQUE,
        "email"	TEXT UNIQUE,
        "role"	TEXT NOT NULL DEFAULT 'Пользователь',
        PRIMARY KEY("id_user" AUTOINCREMENT),
        CHECK(LENGTH("password") >= 6)
    )''')
conn.commit()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS "country" (
       "id_country" INTEGER,
       "title_country" TEXT NOT NULL UNIQUE,
       PRIMARY KEY("id_country" AUTOINCREMENT)
    )''')
conn.commit()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS "city" (
       "id_city" INTEGER,
       "title_city"	TEXT NOT NULL,
       "title_airport" TEXT NOT NULL,
       "id_country"	INTEGER NOT NULL,
       PRIMARY KEY("id_city" AUTOINCREMENT),
       CONSTRAINT "id_country" FOREIGN KEY("id_country") REFERENCES "country"("id_country") ON UPDATE CASCADE
    )''')
conn.commit()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS "hotel" (
        "id_hotel"	INTEGER,
        "title_hotel"	TEXT NOT NULL,
        "id_city"	INTEGER NOT NULL,
        "rating"	INTEGER NOT NULL,
        "sum_in_day"	INTEGER NOT NULL,
        PRIMARY KEY("id_hotel" AUTOINCREMENT),
        CONSTRAINT "id_city" FOREIGN KEY("id_city") REFERENCES "city"("id_city") ON UPDATE CASCADE,
        CHECK("rating" > 0),
        CHECK("sum_in_day" > 0)
    )''')
conn.commit()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS "airport" (
        "id_air"	INTEGER,
        "title_airport"	TEXT NOT NULL,
        "company"	TEXT NOT NULL,
        "sum_km"	INTEGER NOT NULL,
        PRIMARY KEY("id_air" AUTOINCREMENT)
    )''')
conn.commit()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS "distance" (
        "id_distance"	INTEGER,
        "id_airport"	INTEGER NOT NULL,
        "id_city"	INTEGER NOT NULL,
        "dist_km"	INTEGER NOT NULL,
        "time"	TIME NOT NULL,
        PRIMARY KEY("id_distance" AUTOINCREMENT),
        CONSTRAINT "id_airport" FOREIGN KEY("id_airport") REFERENCES "airport"("id_air") ON UPDATE CASCADE,
        CONSTRAINT "id_city" FOREIGN KEY("id_city") REFERENCES "city"("id_city") ON UPDATE CASCADE,
        CHECK("dist_km" > 0)
    )''')
conn.commit()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS "route" (
        "id_route"	INTEGER,
        "DT_depature"	DATETIME NOT NULL,
        "DT_arrival"	DATATIME NOT NULL,
        "distance"	INTEGER NOT NULL,
        "sum"	INTEGER NOT NULL,
        PRIMARY KEY("id_route" AUTOINCREMENT),
        CONSTRAINT "distance" FOREIGN KEY("distance") REFERENCES "distance"("id_distance") ON UPDATE CASCADE,
        CHECK("sum" > 0)
    ) ''')
conn.commit()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS "tour" (
        "id_tour"	INTEGER,
        "id_hotel"	INTEGER NOT NULL,
        "id_route"	INTEGER NOT NULL,
        "duration_trip"	INTEGER NOT NULL,
        "total_sum"	INTEGER NOT NULL,
        "id_user"	INTEGER NOT NULL,
        "DT_pay"	DATETIME NOT NULL,
        PRIMARY KEY("id_tour" AUTOINCREMENT),
        CONSTRAINT "id_hotel" FOREIGN KEY("id_hotel") REFERENCES "hotel"("id_hotel") ON UPDATE CASCADE,
        CONSTRAINT "id_route" FOREIGN KEY("id_route") REFERENCES "route"("id_route") ON UPDATE CASCADE,
        CONSTRAINT "id_user" FOREIGN KEY("id_user") REFERENCES "app_user"("id_user") ON UPDATE CASCADE,
        CHECK("duration_trip" > 0),
        CHECK("total_sum" > 0)
    )''')
conn.commit()

cursor.execute("SELECT * FROM users WHERE login = ?", ('admin',))
result = cursor.fetchone()

if result is None:
    cursor.execute(
        "INSERT INTO users (login, password, role) VALUES (?, ?, ?)",
        ('admin', 'admin2024', 'Админ')
    )
    print("Администратор добавлен.")
else:
    print("Администратор уже существует.")
conn.commit()

conn.close()

