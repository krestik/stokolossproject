
## 🚀 Установка и запуск

Следуй инструкции по порядку, чтобы развернуть проект.

### Шаг 1. Подготовка окружения

1.  Создать в PostgreSQL бд .
2.  Выполнить тестовый скрипт для бд
```sql
DROP TABLE IF EXISTS OrderProduct;
DROP TABLE IF EXISTS "Order";
DROP TABLE IF EXISTS OrderStatus;
DROP TABLE IF EXISTS PickupPoint;
DROP TABLE IF EXISTS Product;
DROP TABLE IF EXISTS ProductUnit;
DROP TABLE IF EXISTS ProductSupplier;
DROP TABLE IF EXISTS ProductManufacturer;
DROP TABLE IF EXISTS ProductCategory;
DROP TABLE IF EXISTS "User";
DROP TABLE IF EXISTS Role;

CREATE TABLE Role (
    role_id SERIAL PRIMARY KEY,
    role_name VARCHAR(100) NOT NULL
);

INSERT INTO Role (role_name) VALUES 
('Администратор'), 
('Менеджер'), 
('Клиент');

CREATE TABLE "User" (
    user_id SERIAL PRIMARY KEY,
    user_surname VARCHAR(100) NOT NULL,
    user_name VARCHAR(100) NOT NULL,
    user_patronymic VARCHAR(100) NOT NULL,
    user_login VARCHAR(100) NOT NULL UNIQUE,
    user_password VARCHAR(100) NOT NULL,
    user_role INT NOT NULL,
    FOREIGN KEY (user_role) REFERENCES Role(role_id)
);

CREATE TABLE ProductCategory (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL
);

CREATE TABLE ProductManufacturer (
    manufacturer_id SERIAL PRIMARY KEY,
    manufacturer_name VARCHAR(100) NOT NULL
);

CREATE TABLE ProductSupplier (
    supplier_id SERIAL PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL
);

CREATE TABLE ProductUnit (
    unit_id SERIAL PRIMARY KEY,
    unit_name VARCHAR(50) NOT NULL
);

CREATE TABLE Product (
    product_article VARCHAR(100) PRIMARY KEY, 
    product_name VARCHAR(255) NOT NULL,
    product_description TEXT,
    product_category INT NOT NULL,
    product_photo VARCHAR(255), 
    product_manufacturer INT NOT NULL,
    product_supplier INT NOT NULL,
    product_cost DECIMAL(19, 4) NOT NULL, 
    product_discount_amount INT DEFAULT 0, 
    product_quantity_in_stock INT NOT NULL,
    product_unit INT NOT NULL,
    
    FOREIGN KEY (product_category) REFERENCES ProductCategory(category_id),
    FOREIGN KEY (product_manufacturer) REFERENCES ProductManufacturer(manufacturer_id),
    FOREIGN KEY (product_supplier) REFERENCES ProductSupplier(supplier_id),
    FOREIGN KEY (product_unit) REFERENCES ProductUnit(unit_id)
);

CREATE TABLE OrderStatus (
    status_id SERIAL PRIMARY KEY,
    status_name VARCHAR(100) NOT NULL
);

CREATE TABLE PickupPoint (
    point_id SERIAL PRIMARY KEY,
    point_address VARCHAR(255) NOT NULL
);

CREATE TABLE "Order" (
    order_id SERIAL PRIMARY KEY,
    order_status INT NOT NULL,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    order_delivery_date TIMESTAMP NOT NULL,
    order_pickup_point INT NOT NULL,
    order_client_id INT, 
    order_code INT NOT NULL,
    
    FOREIGN KEY (order_status) REFERENCES OrderStatus(status_id),
    FOREIGN KEY (order_pickup_point) REFERENCES PickupPoint(point_id),
    FOREIGN KEY (order_client_id) REFERENCES "User"(user_id)
);

CREATE TABLE OrderProduct (
    order_id INT NOT NULL,
    product_article VARCHAR(100) NOT NULL,
    product_quantity INT NOT NULL,
    PRIMARY KEY (order_id, product_article),
    FOREIGN KEY (order_id) REFERENCES "Order"(order_id),
    FOREIGN KEY (product_article) REFERENCES Product(product_article)
);

INSERT INTO "User" (user_surname, user_name, user_patronymic, user_login, user_password, user_role) 
VALUES ('Иванов', 'Иван', 'Иванович', 'admin@name.ru', '12345', 1);

INSERT INTO ProductUnit (unit_name) VALUES ('шт.'), ('пара');

INSERT INTO ProductCategory (category_name) VALUES ('Ботинки'), ('Кроссовки');

INSERT INTO ProductManufacturer (manufacturer_name) VALUES ('Nike'), ('Adidas');

INSERT INTO ProductSupplier (supplier_name) VALUES ('OOO Sport'), ('Mir Obuvi');

INSERT INTO Product (
    product_article, product_name, product_description, product_category, 
    product_photo, product_manufacturer, product_supplier, product_cost, 
    product_discount_amount, product_quantity_in_stock, product_unit
) VALUES 
('A112T4', 'Ботинки зимние', 'Теплые ботинки', 1, '', 1, 1, 5000.00, 10, 20, 2),
('B223F5', 'Кроссовки летние', 'Легкие', 2, 'picture.png', 2, 2, 3500.00, 20, 5, 2);
```



### Шаг 2. Вход в виртуального окружения


```bash

.venv\Scripts\activate.ps1
```

### Шаг 3. Установка зависимостей
```bash
pip install -r requirements.txt
```
### Шаг 4. Настройка базы данных
Откройте pgAdmin (или терминал psql).
Откройте файл db.py в корне проекта и проверьте настройки подключения:

```python
DB_CONFIG = {
    'dbname': 'trade_shoes',
    'user': 'postgres',
    'password': 'YOUR_PASSWORD',  <-- Укажите ваш пароль от PostgreSQL
    'host': 'localhost',
    'port': '5432'
}
```
### Шаг 5. Импорт данных
Чтобы заполнить базу данных товарами и пользователями из Excel:
Убедитесь, что в папке import_files лежат файлы: Tovar.xlsx, user_import.xlsx, Заказ_import.xlsx, Пункты_выдачи_import.xlsx.
Запусти скрипт импорта.
Дождись сообщения === ИМПОРТ ЗАВЕРШЕН ===.
### Шаг 6. Запуск приложения
main.py
## 🔑 Тестовые учетные записи

Данные для проверки функционала (взяты из импортированной БД):

| Роль | Логин | Пароль | Возможности |
| :--- | :--- | :--- | :--- |
| **Администратор** | `94d5ous@gmail.com` | `uzWC67` | Полный доступ (Товары, Заказы, Редактирование) |
| **Менеджер** | `tjde7c@yahoo.com` | `YOyhfR` | Просмотр заказов, управление фильтрами |
| **Клиент** | `5d4zbu@tutanota.com` | `rwVDh9` | Только просмотр каталога |
| **Гость** | *(Кнопка "Войти как гость")* | - | Просмотр каталога без поиска и фильтров |
