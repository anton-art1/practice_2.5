import sqlite3

conn = sqlite3.connect('resource/drink_app.db')
cursor = conn.cursor()

cursor.executescript('''
    CREATE TABLE IF NOT EXISTS drinks (
        id INTEGER PRIMARY KEY, 
        name TEXT, 
        alcohol REAL, 
        volume REAL, 
        quantity INTEGER, 
        price REAL
    );

    CREATE TABLE IF NOT EXISTS ingredients (
        id INTEGER PRIMARY KEY, 
        name TEXT, 
        quantity REAL, 
        unit TEXT, 
        price REAL
    );

    CREATE TABLE IF NOT EXISTS cocktails (
        id INTEGER PRIMARY KEY, 
        name TEXT, 
        price REAL
    );

    CREATE TABLE IF NOT EXISTS composition (
        id INTEGER PRIMARY KEY, 
        cocktail_id INTEGER, 
        drink_id INTEGER, 
        ingredient_id INTEGER, 
        volume REAL
    );

    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY, 
        type TEXT, 
        item_id INTEGER, 
        quantity INTEGER, 
        total REAL
    );
''')
conn.commit()


def main_menu():
    while True:
        print("I LOVE DRINK\n")
        print("1. Напитки")
        print("2. Ингредиенты")
        print("3. Коктейли")
        print("4. Продажи")
        print("5. Пополнение запасов")
        print("6. Отчеты")
        print("0. Выход")
        choice = input("\nВыберите пункт: ")

        if choice == '1':
            drinks_menu()
        elif choice == '2':
            ingredients_menu()
        elif choice == '3':
            cocktails_menu()
        elif choice == '4':
            sales_menu()
        elif choice == '5':
            stock_menu()
        elif choice == '6':
            reports()
        elif choice == '0':
            break
        else:
            print("\nНеверный выбор!")


def drinks_menu():
    while True:
        print("НАПИТКИ\n")
        print("1. Добавить напиток")
        print("2. Список напитков")
        print("3. Назад")
        choice = input("Выбор: ")

        if choice == '1':
            name = input("Название: ")
            alcohol = float(input("Крепость (%): "))
            volume = float(input("Объем бутылки (л): "))
            quantity = int(input("Количество бутылок: "))
            price = float(input("Цена за литр: "))
            cursor.execute("INSERT INTO drinks VALUES (NULL,?,?,?,?,?)",
                           (name, alcohol, volume, quantity, price))
            conn.commit()

        elif choice == '2':
            print("СПИСОК НАПИТКОВ\n")
            drinks = cursor.execute("SELECT * FROM drinks").fetchall()
            if not drinks:
                print("Нет напитков")
            for d in drinks:
                print(f"\nID: {d[0]}")
                print(f"Название: {d[1]}")
                print(f"Крепость: {d[2]}%")
                print(f"Объем: {d[3]} л")
                print(f"В наличии: {d[4]} шт")
                print(f"Цена за бутылку: {d[3] * d[5]:.2f} руб")
                print("-" * 30)

        elif choice == '3':
            break


def ingredients_menu():
    while True:
        print("ИНГРЕДИЕНТЫ\n")
        print("1. Добавить ингредиент")
        print("2. Список ингредиентов")
        print("3. Назад")
        choice = input("Выбор: ")

        if choice == '1':
            name = input("Название: ")
            quantity = float(input("Количество: "))
            unit = input("Единица измерения (л/кг/шт): ")
            price = float(input("Цена за единицу: "))
            cursor.execute("INSERT INTO ingredients VALUES (NULL,?,?,?,?)",
                           (name, quantity, unit, price))
            conn.commit()

        elif choice == '2':
            print("СПИСОК ИНГРЕДИЕНТОВ:")
            ings = cursor.execute("SELECT * FROM ingredients").fetchall()
            if not ings:
                print("Нет ингредиентов")
            for i in ings:
                print(f"\nID: {i[0]}")
                print(f"Название: {i[1]}")
                print(f"Количество: {i[2]} {i[3]}")
                print(f"Цена: {i[4]} руб/{i[3]}")
                print("-" * 30)

        elif choice == '3':
            break


def cocktails_menu():
    while True:
        print("КОКТЕЙЛИ\n")
        print("1. Создать коктейль")
        print("2. Список коктейлей")
        print("3. Детали коктейля")
        print("4. Назад")
        choice = input("Выбор: ")

        if choice == '1':
            name = input("Название коктейля: ")
            price = float(input("Цена коктейля: "))
            cursor.execute("INSERT INTO cocktails VALUES (NULL,?,?)", (name, price))
            cocktail_id = cursor.lastrowid
            conn.commit()

            while True:
                print("\n1. Добавить алкогольный напиток")
                print("2. Добавить ингредиент")
                print("0. Завершить")
                sub = input("Выбор: ")

                if sub == '1':
                    drinks = cursor.execute("SELECT id, name FROM drinks").fetchall()
                    if drinks:
                        print("\nДоступные напитки:")
                        for d in drinks:
                            print(f"{d[0]}: {d[1]}")
                        drink_id = int(input("ID напитка: "))
                        vol = float(input("Объем (л): "))
                        cursor.execute("INSERT INTO composition VALUES (NULL,?,?,NULL,?)",
                                       (cocktail_id, drink_id, vol))
                        conn.commit()
                    else:
                        print("Нет напитков!")

                elif sub == '2':
                    ings = cursor.execute("SELECT id, name FROM ingredients").fetchall()
                    if ings:
                        print("\nДоступные ингредиенты:")
                        for i in ings:
                            print(f"{i[0]}: {i[1]}")
                        ing_id = int(input("ID ингредиента: "))
                        vol = float(input("Количество: "))
                        cursor.execute("INSERT INTO composition VALUES (NULL,?,NULL,?,?)",
                                       (cocktail_id, ing_id, vol))
                        conn.commit()
                    else:
                        print("Нет ингредиентов!")

                elif sub == '0':
                    break
            print("Коктейль создан!")

        elif choice == '2':
            print("СПИСОК КОКТЕЙЛЕЙ\n")
            cock = cursor.execute("SELECT * FROM cocktails").fetchall()
            if not cock:
                print("Нет коктейлей")
            for c in cock:
                print(f"ID: {c[0]}")
                print(f"Название: {c[1]}")
                print(f"Цена: {c[2]} руб")
                print("-" * 30)

        elif choice == '3':
            cock_id = int(input("ID коктейля: "))
            cock = cursor.execute("SELECT * FROM cocktails WHERE id=?", (cock_id,)).fetchone()
            if not cock:
                print("Коктейль не найден")
                continue


            print(f"Название: {cock[1]}")
            print(f"Цена: {cock[2]} руб")
            print("Состав:")
            comp = cursor.execute('''
                SELECT c.volume, d.name, i.name, d.alcohol 
                FROM composition c
                LEFT JOIN drinks d ON c.drink_id = d.id
                LEFT JOIN ingredients i ON c.ingredient_id = i.id
                WHERE c.cocktail_id=?
            ''', (cock_id,)).fetchall()

            total_vol = 0
            total_alcohol = 0

            for item in comp:
                if item[1]:
                    print(f" {item[1]} (алкогольный): {item[0]} л")
                    total_alcohol += item[0] * (item[3] / 100)
                    total_vol += item[0]
                else:
                    print(f" {item[2]}: {item[0]}")
                    total_vol += item[0]

            if total_vol > 0 and total_alcohol > 0:
                print(f"\nКрепость коктейля: {(total_alcohol / total_vol * 100):.1f}%")

        elif choice == '4':
            break


def sales_menu():
    while True:
        print("ПРОДАЖИ")
        print("1. Продать коктейль")
        print("2. Продать напиток")
        print("3. Назад")
        choice = input("Выбор: ")

        if choice == '1':
            cock = cursor.execute("SELECT * FROM cocktails").fetchall()
            if not cock:
                print("Нет коктейлей")
                continue
            print("\nДоступные коктейли:")
            for c in cock:
                print(f"{c[0]}: {c[1]} - {c[2]} руб")
            cock_id = int(input("ID коктейля: "))
            qty = int(input("Количество: "))

            comp = cursor.execute("SELECT * FROM composition WHERE cocktail_id=?", (cock_id,)).fetchall()
            can_sell = True
            for item in comp:
                if item[2]:
                    drink = cursor.execute("SELECT quantity FROM drinks WHERE id=?", (item[2],)).fetchone()
                    if not drink or drink[0] < item[4] * qty:
                        can_sell = False
                        print(
                            f"Недостаточно {cursor.execute('SELECT name FROM drinks WHERE id=?', (item[2],)).fetchone()[0]}")
                        break
                else:
                    ing = cursor.execute("SELECT quantity, name FROM ingredients WHERE id=?", (item[3],)).fetchone()
                    if not ing or ing[0] < item[4] * qty:
                        can_sell = False
                        print(f"Недостаточно {ing[1]}")
                        break

            if not can_sell:
                continue

            for item in comp:
                if item[2]:
                    cursor.execute("UPDATE drinks SET quantity = quantity - ? WHERE id=?",
                                   (item[4] * qty, item[2]))
                else:
                    cursor.execute("UPDATE ingredients SET quantity = quantity - ? WHERE id=?",
                                   (item[4] * qty, item[3]))

            price = cursor.execute("SELECT price FROM cocktails WHERE id=?", (cock_id,)).fetchone()[0]
            total = price * qty
            cursor.execute("INSERT INTO sales VALUES (NULL,?,?,?,?)", ('cocktail', cock_id, qty, total))
            conn.commit()
            print(f"Продажа выполнена! Сумма: {total} руб")

        elif choice == '2':
            drinks = cursor.execute("SELECT * FROM drinks").fetchall()
            if not drinks:
                print("Нет напитков")
                continue
            print("\nДоступные напитки:")
            for d in drinks:
                print(f"{d[0]}: {d[1]} - {d[3] * d[5]:.2f} руб/шт (в наличии: {d[4]})")
            drink_id = int(input("ID напитка: "))
            qty = int(input("Количество: "))

            drink = cursor.execute("SELECT * FROM drinks WHERE id=?", (drink_id,)).fetchone()
            if drink[4] < qty:
                print("Недостаточно на складе!")
                continue

            cursor.execute("UPDATE drinks SET quantity = quantity - ? WHERE id=?", (qty, drink_id))
            total = drink[3] * drink[5] * qty
            cursor.execute("INSERT INTO sales VALUES (NULL,?,?,?,?)", ('drink', drink_id, qty, total))
            conn.commit()
            print(f"Продажа выполнена! Сумма: {total:.2f} руб")

        elif choice == '3':
            break


def stock_menu():
    while True:
        print("ПОПОЛНЕНИЕ ЗАПАСОВ\n")
        print("1. Пополнить напитки")
        print("2. Пополнить ингредиенты")
        print("3. Назад")
        choice = input("Выбор: ")

        if choice == '1':
            drinks = cursor.execute("SELECT id, name, quantity FROM drinks").fetchall()
            if not drinks:
                print("Нет напитков")
                continue
            print("\nТекущие запасы:")
            for d in drinks:
                print(f"{d[0]}: {d[1]} - {d[2]} шт")
            drink_id = int(input("ID напитка для пополнения: "))
            qty = int(input("Количество для добавления: "))
            cursor.execute("UPDATE drinks SET quantity = quantity + ? WHERE id=?", (qty, drink_id))
            conn.commit()
            print("Запасы пополнены!")

        elif choice == '2':
            ings = cursor.execute("SELECT id, name, quantity FROM ingredients").fetchall()
            if not ings:
                print("Нет ингредиентов")
                continue
            print("\nТекущие запасы:")
            for i in ings:
                print(f"{i[0]}: {i[1]} - {i[2]}")
            ing_id = int(input("ID ингредиента для пополнения: "))
            qty = float(input("Количество для добавления: "))
            cursor.execute("UPDATE ingredients SET quantity = quantity + ? WHERE id=?", (qty, ing_id))
            conn.commit()
            print("Запасы пополнены!")

        elif choice == '3':
            break


def reports():
    print("ОТЧЕТЫ")

    total = cursor.execute("SELECT SUM(total) FROM sales").fetchone()[0]
    if total is None:
        total = 0
    print(f"\nОбщая выручка: {total:.2f} руб")

    print("\nТекущие остатки:")
    print("\nНапитки:")
    for d in cursor.execute("SELECT name, quantity FROM drinks WHERE quantity > 0"):
        print(f"  {d[0]}: {d[1]} шт")

    print("\nИнгредиенты:")
    for i in cursor.execute("SELECT name, quantity, unit FROM ingredients WHERE quantity > 0"):
        print(f"  {i[0]}: {i[1]} {i[2]}")


if __name__ == "__main__":
    main_menu()
    conn.close()