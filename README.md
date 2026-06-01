# Тестовое задание: управление Департаментами.

Данное приложение адаптировано для запуска в Docker Desktop с использованием Django и PostgreSQL
Приложение позволяет создавать в базе данных подразделения, сотрудников и управлять ими.

В данной версии приложения реализована возможность:
- строить деревья подразделений;
- отображать сведения о подразделении с глубиной от 1 до 5 вложенности дочерних подразделений;
- переводить подразделение под управление другого;
- создавать сотрудников в подразделениях;
- удалять подразделения в двух режимах: `cascade` (полное удаление) и `reassign` (удаление с переводом сотрудников в другое подразделение).

## Установка
1.  Клонируйте репозиторий:

```bash
git clone https://github.com/vitalya-tim-sketch/department-api-test-task.git
cd department-api-test-task
```

2. Создайте файл .env в корне проекта по примеру .env.example

3. Запустите с помощью команды в терминале:
docker-compose up --build

4. В отдельном терминале примените миграции с помощью команды:
docker-compose exec web python manage.py migrate

5. API будет доступно по адресу:
http://localhost:8000/api/departments/

### Использование (Postman)

Эндпоинты:
POST /api/departments/ — создать подразделение

POST /api/departments/{id}/employees/ — добавить сотрудника

GET /api/departments/{id}/?depth=1&include_employees=true — получить подразделение с сотрудниками и дочерними отделами

PATCH /api/departments/{id}/ — переместить подразделение

DELETE /api/departments/{id}/?mode=cascade — удалить с каскадом

DELETE /api/departments/{id}/?mode=reassign&reassign_to_department_id={id} — удалить с переназначением сотрудников

Примеры запросов
создать подразделение:
{
    "name": "IT Department",
    "parent_id": null
}

создать сотрудника:
{
    "full_name": "Иван Иванов",
    "position": "Python разработчик",
    "hired_at": "2026-06-01"
}
