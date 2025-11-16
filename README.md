**Данный проект посвещён AI агенту для ГБУ, вся актуальная информация будет написана здесь.**

# **СТРУКТУРА ПРОЕКТА**

## **Общее**

**_backend_**

> _Папка бегенда, здесь располагается FASTapi сервис. В папке routers будет два роутера, один будет отвечать за работу с базой данных, второй будет отвечать за работу с ai_моделью. В роутерах прописываем только end поинты и обработка данных. END поинты называть нужно, чтобы они точно отражали их назначение. В папке schemas будут располагаться pydantic схемы для валидации данных (если понадобятся, но это считается хорошим тоном)._

**_frontend_**

> _Папка где будет располагаться код клиента_

**_Ветки_**

> _Личные ветки можно настраивать как удобно из общих веток будет ветка main и ветка dev. В ветке main будет располагаться рабочий код, который проверен нами и который уже не подлежит глобальным изменениям. В ветке dev будет располагаться код перед тем как попасть в ветку main, в ветку dev мы будем пушить свой код, мерджить его и редактировать там а потом отправлять в main_

**P.S.**

*Хорошим тоном считается продумать структуру end поинтов заранее, но так как у нас мало времени, делаем по ходу развития событий*

## **Структура базы данных**

### Таблицы
 #### _employees_
```sql
CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) NOT NULL);
```
#### _clients_
```sql
CREATE TABLE clients (
    id TEXT PRIMARY KEY,
    FIO VARCHAR(100));
```
#### _departure_information_
```sql
CREATE TABLE departure_information(
    id INTEGER PRIMARY KEY,
    id_client TEXT REFERENCES clients(id) ON DELETE SET NULL,
	purpose VARCHAR(50) CHECK (purpose IN ('Урегулирование ПЗ', 'Осмотр места ведения бизнеса', 'Осмотр залога')) NULL,
	business_address TEXT,
	client_address TEXT,
	client_phone_number VARCHAR(30),
	information_loan_agreement TEXT,
	problematic_criteria TEXT,
	availability_agreement_r_m VARCHAR(5) CHECK (availability_agreement_r_m IN ('Да', 'Нет')) NULL,
	availability_deposit VARCHAR(5) CHECK (availability_deposit IN ('Да', 'Нет')) NULL,
	deposit_things JSON,
	deposit_price INTEGER,
	date_making TIMESTAMPTZ);
```
