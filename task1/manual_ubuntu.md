# Лабораторная работа №1 — Руководство для Ubuntu

## 1. Создание виртуальной машины

1. Скачайте ISO-образ Ubuntu Desktop с https://ubuntu.com/download/desktop (актуальная версия — 24.04 LTS).
2. Откройте VirtualBox (или VMware). Нажмите **Создать**.
3. Укажите параметры:
   - Имя: `Ubuntu-Lab`
   - Тип: Linux / Ubuntu (64-bit)
   - Оперативная память: 2048 МБ (или более)
   - Жёсткий диск: 25 ГБ (динамический)
4. В настройках ВМ → Система → Процессор: выделите 2 ядра.
5. Подключите скачанный ISO-образ: Настройки → Носители → Контроллер IDE → выберите ISO.
6. Запустите ВМ и следуйте инструкциям установки Ubuntu.
7. После установки перезагрузите ВМ и извлеките ISO из привода.

## 2. Установка Apache

Откройте терминал (`Ctrl+Alt+T`) и выполните:

```bash
sudo apt update
sudo apt install -y apache2
```

Проверьте, что Apache запущен:

```bash
sudo systemctl status apache2
```

Откройте браузер и перейдите по адресу `http://localhost` — должна появиться страница Apache.

## 3. Установка Python

Python 3 обычно уже предустановлен в Ubuntu. Проверьте:

```bash
python3 --version
```

Если Python не установлен:

```bash
sudo apt install -y python3
```

## 4. Проверка pip

```bash
pip3 --version
```

Если pip не установлен:

```bash
sudo apt install -y python3-pip
```

## 5. Установка среды разработки

### Вариант A: VS Code

```bash
sudo snap install code --classic
```

После установки откройте VS Code и установите расширение **Python** (ms-python.python) через панель расширений (`Ctrl+Shift+X`).

### Вариант B: PyCharm

```bash
sudo snap install pycharm-community --classic
```

## 6. Настройка CGI в Apache

### 6.1. Включите модуль CGI

```bash
sudo a2enmod cgid
```

### 6.2. Настройте Apache на выполнение .py файлов

Создайте конфигурационный файл:

```bash
sudo nano /etc/apache2/conf-available/python-cgi.conf
```

Вставьте следующее содержимое:

```apache
<Directory "/var/www/html">
    Options +ExecCGI
    AddHandler cgi-script .py
</Directory>
```

Сохраните файл (`Ctrl+O`, `Enter`, `Ctrl+X`).

Активируйте конфигурацию:

```bash
sudo a2enconf python-cgi
```

### 6.3. Перезапустите Apache

```bash
sudo systemctl restart apache2
```

## 7. Создание тестового приложения

### 7.1. Определите путь к Python

```bash
which python3
```

Запомните результат (например, `/usr/bin/python3`).

### 7.2. Создайте файл app.py

```bash
sudo nano /var/www/html/app.py
```

Вставьте следующий код (замените путь в первой строке на результат команды `which python3`):

```python
#!/usr/bin/python3

import platform
import sys


def get_os_info():
    return platform.system(), platform.release(), platform.version()


def render_html(system, release, version):
    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>CGI OS Info</title>
</head>
<body style="font-family: Arial, sans-serif;">
<h1>Python CGI works!</h1>
<p><b>Operating System:</b> {system} {release}</p>
<p><b>Version:</b> {version}</p>
</body>
</html>
"""


def run_cgi():
    system, release, version = get_os_info()
    body = render_html(system, release, version).encode("utf-8")
    sys.stdout.write("Content-Type: text/html; charset=utf-8\r\n")
    sys.stdout.write(f"Content-Length: {len(body)}\r\n\r\n")
    sys.stdout.flush()
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    run_cgi()
```

Сохраните файл (`Ctrl+O`, `Enter`, `Ctrl+X`).

### 7.3. Сделайте файл исполняемым

```bash
sudo chmod +x /var/www/html/app.py
```

## 8. Проверка работы

Откройте браузер и перейдите по адресу:

```
http://localhost/app.py
```

На странице должно отобразиться:
- Заголовок **Python CGI works!**
- Название операционной системы (Linux)
- Версия ядра

## 9. Снятие скриншота

Нажмите клавишу `PrtSc` (Print Screen) для снятия скриншота всего рабочего стола с открытым браузером. Скриншот сохранится в папку `~/Pictures/Screenshots/`.

## Устранение неполадок

### Ошибка 403 Forbidden
Проверьте права доступа к файлу:
```bash
ls -la /var/www/html/app.py
```
Файл должен быть исполняемым (`-rwxr-xr-x`).

### Ошибка 500 Internal Server Error
Проверьте лог ошибок Apache:
```bash
sudo tail -20 /var/log/apache2/error.log
```

Частые причины:
- Неправильный путь к Python в первой строке файла (shebang)
- Отсутствие прав на исполнение
- Ошибки в синтаксисе Python

### Страница показывает исходный код вместо результата
Модуль CGI не активирован. Повторите шаги 6.1–6.3 и перезапустите Apache.
