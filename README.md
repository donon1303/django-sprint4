# Блогикум. Часть 3

Учебный блог на Django 5.1.1 и Python 3.12. Авторы могут создавать публикации с изображениями, планировать дату выхода и редактировать профиль. Читатели могут оставлять комментарии и управлять своими комментариями.

## Локальный запуск

Из корня проекта создайте окружение командой `python -m venv venv` и активируйте его. В PowerShell используйте `.\venv\Scripts\Activate.ps1`, в Linux и macOS — `source venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python blogicum/manage.py migrate
python blogicum/manage.py loaddata db.json
python blogicum/manage.py runserver
```

Загрузка демонстрационных данных необязательна. Откройте http://127.0.0.1:8000/ и зарегистрируйтесь. Письма для восстановления пароля сохраняются в каталоге sent_emails. Настройки предназначены для локальной разработки.

## Проверка

```sh
python -m pytest
python blogicum/manage.py test blog.test_access
python -m flake8 blogicum
```
