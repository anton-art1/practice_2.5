import tkinter as tk
from tkinter import ttk, messagebox
import requests
import sqlite3

URL = "https://www.cbr-xml-daily.ru/daily_json.js"
DB_FILE = 'resource/currency.db'

currencies = {}


def init_database():
    conn = sqlite3.connect(DB_FILE)
    try:
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS group_currencies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_id INTEGER NOT NULL,
                currency_code TEXT NOT NULL,
                FOREIGN KEY (group_id) REFERENCES groups (id) ON DELETE CASCADE,
                UNIQUE(group_id, currency_code)
            )
        ''')

        conn.commit()
    finally:
        conn.close()


def load_currencies():
    global currencies
    try:
        response = requests.get(URL)
        if response.status_code == 200:
            data = response.json()
            currencies = data['Valute']
            update_currencies_list()
            messagebox.showinfo("Успех", f"Загружено {len(currencies)} валют")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Ошибка при загрузке: {str(e)}")


def update_currencies_list():
    listbox.delete(0, tk.END)
    for code, data in currencies.items():
        listbox.insert(tk.END, f"{code} - {data['Name']} - {data['Value']:.2f}₽")


def show_currency_details():
    selection = listbox.curselection()
    if not selection:
        messagebox.showwarning("Предупреждение", "Выберите валюту")
        return

    code = listbox.get(selection[0]).split(' - ')[0]
    if code in currencies:
        data = currencies[code]
        details = f"""
        Валюта: {code}
        Название: {data['Name']}
        Номинал: {data['Nominal']}
        Курс: {data['Value']:.4f} ₽
        Предыдущий курс: {data['Previous']:.4f} ₽
        """
        messagebox.showinfo(f"Детали валюты {code}", details)


def create_group():
    group_name = group_entry.get().strip()
    if not group_name:
        messagebox.showwarning("Предупреждение", "Введите название группы")
        return

    conn = sqlite3.connect(DB_FILE)
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO groups (name) VALUES (?)", (group_name,))
        conn.commit()

        update_groups_combo()
        group_entry.delete(0, tk.END)
    except sqlite3.IntegrityError:
        messagebox.showwarning("Предупреждение", "Группа уже существует")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Ошибка при создании группы: {str(e)}")
    finally:
        conn.close()


def get_all_groups():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM groups ORDER BY name")
        return cursor.fetchall()
    finally:
        conn.close()


def update_groups_combo():
    groups = get_all_groups()
    groups_combo['values'] = [group['name'] for group in groups]
    if groups:
        groups_combo.set(groups[0]['name'])
        update_group_display()
    else:
        groups_combo.set('')
        group_listbox.delete(0, tk.END)


def get_group_id(group_name):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM groups WHERE name = ?", (group_name,))
        result = cursor.fetchone()
        return result['id'] if result else None
    finally:
        conn.close()


def add_to_group():
    if not get_all_groups():
        messagebox.showwarning("Предупреждение", "Сначала создайте группу")
        return

    selection = listbox.curselection()
    if not selection:
        messagebox.showwarning("Предупреждение", "Выберите валюту")
        return

    group_name = groups_combo.get()
    if not group_name:
        messagebox.showwarning("Предупреждение", "Выберите группу")
        return

    group_id = get_group_id(group_name)
    code = listbox.get(selection[0]).split(' - ')[0]

    conn = sqlite3.connect(DB_FILE)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO group_currencies (group_id, currency_code) VALUES (?, ?)",
            (group_id, code)
        )
        conn.commit()

        update_group_display()
    except sqlite3.IntegrityError:
        messagebox.showinfo("Информация", f"Валюта {code} уже в группе")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Ошибка при добавлении: {str(e)}")
    finally:
        conn.close()


def remove_from_group():
    selection = group_listbox.curselection()
    if not selection:
        messagebox.showwarning("Предупреждение", "Выберите валюту в группе")
        return

    group_name = groups_combo.get()
    if not group_name:
        return

    code = group_listbox.get(selection[0]).split(' - ')[0]
    group_id = get_group_id(group_name)

    conn = sqlite3.connect(DB_FILE)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM group_currencies WHERE group_id = ? AND currency_code = ?",
            (group_id, code)
        )
        conn.commit()

        update_group_display()
    except Exception as e:
        messagebox.showerror("Ошибка", f"Ошибка при удалении: {str(e)}")
    finally:
        conn.close()


def update_group_display():
    group_listbox.delete(0, tk.END)
    group_name = groups_combo.get()

    if not group_name:
        return

    group_id = get_group_id(group_name)
    if not group_id:
        return

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT currency_code FROM group_currencies WHERE group_id = ?",
            (group_id,)
        )

        for row in cursor.fetchall():
            code = row['currency_code']
            if code in currencies:
                data = currencies[code]
                group_listbox.insert(
                    tk.END,
                    f"{code} - {data['Name']} - {data['Value']:.2f}₽"
                )
    finally:
        conn.close()


def delete_group():
    group_name = groups_combo.get()
    if not group_name:
        messagebox.showwarning("Предупреждение", "Выберите группу")
        return

    if not messagebox.askyesno("Подтверждение", f"Удалить группу '{group_name}'?"):
        return

    group_id = get_group_id(group_name)

    conn = sqlite3.connect(DB_FILE)
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM groups WHERE id = ?", (group_id,))
        conn.commit()

        update_groups_combo()
        group_listbox.delete(0, tk.END)
    except Exception as e:
        messagebox.showerror("Ошибка", f"Ошибка при удалении группы: {str(e)}")
    finally:
        conn.close()


def load_groups():
    update_groups_combo()


def on_group_select(event):
    update_group_display()


root = tk.Tk()
root.title("Курсы валют")
root.geometry("800x550")

init_database()

top_frame = tk.Frame(root)
top_frame.pack(fill=tk.X)

tk.Button(top_frame, text="Загрузить курсы", command=load_currencies).pack(side=tk.LEFT)
tk.Button(top_frame, text="Загрузить группы", command=load_groups).pack(side=tk.LEFT)

main_frame = tk.Frame(root)
main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

left_frame = tk.LabelFrame(main_frame, text="Все валюты")
left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

listbox = tk.Listbox(left_frame)
listbox.pack(fill=tk.BOTH, expand=True)

left_buttons = tk.Frame(left_frame)
left_buttons.pack(fill=tk.X)
tk.Button(left_buttons, text="Детали", command=show_currency_details).pack(side=tk.LEFT)
tk.Button(left_buttons, text="→ В группу", command=add_to_group).pack(side=tk.LEFT)

right_frame = tk.LabelFrame(main_frame, text="Группы валют")
right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

create_frame = tk.Frame(right_frame)
create_frame.pack(fill=tk.X)

group_entry = tk.Entry(create_frame)
group_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
tk.Button(create_frame, text="Создать", command=create_group).pack(side=tk.RIGHT)

select_frame = tk.Frame(right_frame)
select_frame.pack(fill=tk.X)

tk.Label(select_frame, text="Группа:").pack(side=tk.LEFT)
groups_combo = ttk.Combobox(select_frame, state="readonly")
groups_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
groups_combo.bind('<<ComboboxSelected>>', on_group_select)

group_listbox = tk.Listbox(right_frame)
group_listbox.pack(fill=tk.BOTH, expand=True)

group_buttons = tk.Frame(right_frame)
group_buttons.pack(fill=tk.X)
tk.Button(group_buttons, text="Удалить из группы", command=remove_from_group).pack(side=tk.LEFT)
tk.Button(group_buttons, text="Удалить группу", command=delete_group).pack(side=tk.LEFT)

load_currencies()
load_groups()
F
root.mainloop()