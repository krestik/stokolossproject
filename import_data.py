import pandas as pd
import psycopg2
import os
from datetime import datetime
from db import DB_CONFIG

BASE_DIR = os.path.dirname(__file__)
IMPORT_DIR = os.path.join(BASE_DIR, 'import_files')


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_or_create(cursor, table, id_column, name_column, value):
    query_select = f'SELECT {id_column} FROM {table} WHERE {name_column} = %s'
    cursor.execute(query_select, (value,))
    result = cursor.fetchone()

    if result:
        return result[0]
    else:
        query_insert = f'INSERT INTO {table} ({name_column}) VALUES (%s) RETURNING {id_column}'
        cursor.execute(query_insert, (value,))
        new_id = cursor.fetchone()[0]
        return new_id


def clean_date(date_val):
    if pd.isnull(date_val):
        return datetime.now()

    if isinstance(date_val, datetime):
        return date_val

    date_str = str(date_val).strip()

    if "30.02" in date_str or "29.02" in date_str:
        date_str = date_str.replace("30.02", "28.02").replace("29.02", "28.02")

    try:
        return datetime.strptime(date_str, "%d.%m.%Y")
    except ValueError:
        print(f"Внимание: Некорректная дата '{date_val}', заменена на сегодня.")
        return datetime.now()


def import_points():
    print("--- Импорт пунктов выдачи ---")
    file_path = os.path.join(IMPORT_DIR, 'Пункты_выдачи_import.xlsx')
    if not os.path.exists(file_path):
        print(f"Файл {file_path} не найден!")
        return

    df = pd.read_excel(file_path, header=None)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("TRUNCATE TABLE PickupPoint RESTART IDENTITY CASCADE;")
        for index, row in df.iterrows():
            address = str(row[0]).strip()
            cursor.execute("INSERT INTO PickupPoint (point_address) VALUES (%s)", (address,))
        conn.commit()
        print("Пункты выдачи загружены.")
    except Exception as e:
        conn.rollback()
        print("Ошибка при импорте пунктов:", e)
    finally:
        conn.close()


def import_users():
    print("--- Импорт пользователей ---")
    file_path = os.path.join(IMPORT_DIR, 'user_import.xlsx')
    if not os.path.exists(file_path):
        print("Файл пользователей не найден")
        return

    df = pd.read_excel(file_path)
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("TRUNCATE TABLE \"User\" RESTART IDENTITY CASCADE;")
        for index, row in df.iterrows():
            role_name = row['Роль сотрудника']
            fio = row['ФИО'].split()
            login = row['Логин']
            password = row['Пароль']
            surname = fio[0]
            name = fio[1]
            patronymic = fio[2] if len(fio) > 2 else ''

            role_id = get_or_create(cursor, "Role", "role_id", "role_name", role_name)
            cursor.execute("""
                INSERT INTO "User" (user_surname, user_name, user_patronymic, user_login, user_password, user_role)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (surname, name, patronymic, login, password, role_id))
        conn.commit()
        print("Пользователи загружены.")
    except Exception as e:
        conn.rollback()
        print("Ошибка пользователей:", e)
    finally:
        conn.close()


def import_products():
    print("--- Импорт товаров ---")
    file_path = os.path.join(IMPORT_DIR, 'Tovar.xlsx')
    if not os.path.exists(file_path):
        print("Файл товаров не найден")
        return

    df = pd.read_excel(file_path)
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("TRUNCATE TABLE Product RESTART IDENTITY CASCADE;")
        for index, row in df.iterrows():
            unit_id = get_or_create(cursor, "ProductUnit", "unit_id", "unit_name", row['Единица измерения'])
            cat_id = get_or_create(cursor, "ProductCategory", "category_id", "category_name", row['Категория товара'])
            manuf_id = get_or_create(cursor, "ProductManufacturer", "manufacturer_id", "manufacturer_name",
                                     row['Производитель'])
            supp_id = get_or_create(cursor, "ProductSupplier", "supplier_id", "supplier_name", row['Поставщик'])

            cursor.execute("""
                INSERT INTO Product (
                    product_article, product_name, product_description, product_category, 
                    product_photo, product_manufacturer, product_supplier, product_cost, 
                    product_discount_amount, product_quantity_in_stock, product_unit
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                row['Артикул'], row['Наименование товара'], row['Описание товара'], cat_id,
                row['Фото'], manuf_id, supp_id, row['Цена'],
                row['Действующая скидка'], row['Кол-во на складе'], unit_id
            ))
        conn.commit()
        print("Товары загружены.")
    except Exception as e:
        conn.rollback()
        print("Ошибка товаров:", e)
    finally:
        conn.close()


def import_orders():
    print("--- Импорт заказов ---")
    file_path = os.path.join(IMPORT_DIR, 'Заказ_import.xlsx')
    if not os.path.exists(file_path):
        print("Файл заказов не найден")
        return

    df = pd.read_excel(file_path)
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("TRUNCATE TABLE \"Order\" RESTART IDENTITY CASCADE;")

        for index, row in df.iterrows():
            status_id = get_or_create(cursor, "OrderStatus", "status_id", "status_name", row['Статус заказа'])
            pickup_id = int(row['Адрес пункта выдачи'])

            order_date = clean_date(row['Дата заказа'])
            delivery_date = clean_date(row['Дата доставки'])

            fio_parts = row['ФИО авторизированного клиента'].split()
            if len(fio_parts) >= 2:
                s, n = fio_parts[0], fio_parts[1]
                cursor.execute("""
                    SELECT user_id FROM "User" 
                    WHERE user_surname = %s AND user_name = %s
                """, (s, n))
                res = cursor.fetchone()
                client_id = res[0] if res else None
            else:
                client_id = None

            cursor.execute("""
                INSERT INTO "Order" (order_status, order_date, order_delivery_date, order_pickup_point, order_client_id, order_code)
                VALUES (%s, %s, %s, %s, %s, %s) RETURNING order_id
            """, (status_id, order_date, delivery_date, pickup_id, client_id, row['Код для получения']))

            new_order_id = cursor.fetchone()[0]

            raw_items = str(row['Артикул заказа']).replace(" ", "").split(',')
            for i in range(0, len(raw_items), 2):
                if i + 1 < len(raw_items):
                    article = raw_items[i]
                    count = int(raw_items[i + 1])
                    cursor.execute("SELECT product_article FROM Product WHERE product_article = %s", (article,))
                    if cursor.fetchone():
                        cursor.execute("""
                            INSERT INTO OrderProduct (order_id, product_article, product_quantity)
                            VALUES (%s, %s, %s)
                        """, (new_order_id, article, count))

        conn.commit()
        print("Заказы загружены.")
    except Exception as e:
        conn.rollback()
        print("Ошибка заказов:", e)
    finally:
        conn.close()


if __name__ == "__main__":
    import_points()
    import_users()
    import_products()
    import_orders()
    print("=== ИМПОРТ ЗАВЕРШЕН ===")