# Лабораторная работа №1 — Руководство для Windows

## 1. Создание виртуальной машины

1. Скачайте ISO-образ Windows с https://www.microsoft.com/software-download/ (актуальная версия — Windows 11).
2. Откройте VirtualBox (или VMware). Нажмите **Создать**.
3. Укажите параметры:
   - Имя: `Windows-Lab`
   - Тип: Microsoft Windows / Windows 11 (64-bit)
   - Оперативная память: 4096 МБ (минимум для Windows 11)
   - Жёсткий диск: 50 ГБ (динамический)
4. В настройках ВМ → Система → Процессор: выделите 2 ядра.
5. Если Windows 11: в настройках включите EFI (Система → Включить EFI) и добавьте контроллер TPM (если используете VirtualBox 7+).
6. Подключите ISO: Настройки → Носители → выберите ISO.
7. Запустите ВМ и следуйте инструкциям установки Windows.

## 2. Установка Python

1. Откройте браузер в ВМ и перейдите на https://www.python.org/downloads/
2. Скачайте последнюю версию Python (например, 3.13.x).
3. Запустите установщик.
4. **Важно:** На первом экране установки поставьте галочку **"Add python.exe to PATH"**.
5. Нажмите **Install Now**.
6. После установки откройте **Командную строку** (`Win+R` → `cmd` → Enter) и проверьте:

```cmd
python --version
pip --version
```

## 3. Установка Apache

### 3.1. Скачайте Apache

1. Перейдите на https://www.apachelounge.com/download/
2. Скачайте **Apache 2.4.x Win64** (файл `httpd-2.4.x-winXX-VSxx.zip`).
3. Также скачайте и установите **Visual C++ Redistributable** (ссылка указана на странице загрузки Apache), если он ещё не установлен.

### 3.2. Установите Apache

1. Распакуйте скачанный ZIP-архив.
2. Скопируйте папку `Apache24` в корень диска `C:\`, чтобы получилось `C:\Apache24`.
3. Откройте **Командную строку от имени администратора** (`Win+R` → `cmd` → `Ctrl+Shift+Enter`).
4. Установите Apache как службу:

```cmd
cd C:\Apache24\bin
httpd.exe -k install
```

5. Запустите Apache:

```cmd
httpd.exe -k start
```

6. Откройте браузер и перейдите на `http://localhost` — должна появиться страница **"It works!"**.

## 4. Установка среды разработки

### Вариант A: VS Code

1. Скачайте с https://code.visualstudio.com/
2. Установите, следуя инструкциям.
3. Откройте VS Code → перейдите в Extensions (`Ctrl+Shift+X`) → найдите и установите расширение **Python** (ms-python.python).

### Вариант B: PyCharm Community

1. Скачайте с https://www.jetbrains.com/pycharm/download/ (выберите Community Edition).
2. Установите, следуя инструкциям.

## 5. Настройка CGI в Apache

### 5.1. Откройте конфигурационный файл Apache

Откройте файл `C:\Apache24\conf\httpd.conf` в текстовом редакторе (Блокнот или VS Code) **от имени администратора**.

### 5.2. Включите модуль CGI

Найдите строку (используйте `Ctrl+F`):

```
#LoadModule cgi_module modules/mod_cgi.so
```

Уберите символ `#` в начале строки, чтобы получилось:

```
LoadModule cgi_module modules/mod_cgi.so
```

### 5.3. Добавьте обработчик Python

Найдите блок `<Directory "C:/Apache24/htdocs">` (или аналогичный). Внутри этого блока добавьте:

```apache
Options +ExecCGI
AddHandler cgi-script .py
```

Итоговый блок должен выглядеть примерно так:

```apache
<Directory "C:/Apache24/htdocs">
    Options Indexes FollowSymLinks ExecCGI
    AddHandler cgi-script .py
    AllowOverride None
    Require all granted
</Directory>
```

### 5.4. Сохраните файл и перезапустите Apache

```cmd
C:\Apache24\bin\httpd.exe -k restart
```

## 6. Создание тестового приложения

### 6.1. Определите путь к Python

Откройте Командную строку и выполните:

```cmd
where python
```

Запомните результат (например, `C:\Python313\python.exe` или `C:\Users\User\AppData\Local\Programs\Python\Python313\python.exe`).

### 6.2. Создайте файл app.py

Откройте текстовый редактор и создайте файл `C:\Apache24\htdocs\app.py` со следующим содержимым.

**Важно:** В первой строке укажите путь к Python, полученный на предыдущем шаге. Используйте прямые слеши (`/`) или двойные обратные (`\\`).

```python
#!C:/Python313/python.exe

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

Сохраните файл.

## 7. Проверка работы

Откройте браузер и перейдите по адресу:

```
http://localhost/app.py
```

На странице должно отобразиться:
- Заголовок **Python CGI works!**
- Название операционной системы (Windows)
- Версия Windows

## 8. Снятие скриншота

Нажмите `Win+Shift+S` (Ножницы) или `PrtSc` для снятия скриншота рабочего стола с открытым браузером. Сохраните скриншот.

## Устранение неполадок

### Ошибка 403 Forbidden
- Убедитесь, что в блоке `<Directory>` есть `Options +ExecCGI` и `AddHandler cgi-script .py`.
- Проверьте, что стоит `Require all granted`.

### Ошибка 500 Internal Server Error
Проверьте лог ошибок Apache:

```cmd
type C:\Apache24\logs\error.log
```

Частые причины:
- **Неправильный путь к Python** в первой строке файла (shebang `#!...`). Путь должен точно совпадать с результатом `where python`.
- **Кодировка файла.** Файл `app.py` должен быть сохранён в кодировке UTF-8 без BOM. В Блокноте: Файл → Сохранить как → Кодировка: UTF-8.
- **Окончания строк.** Если файл создавался в Linux и перенесён в Windows, могут быть проблемы с символами конца строки. Пересохраните файл в Windows.

### Страница показывает исходный код Python
- Модуль CGI не включён. Проверьте, что строка `LoadModule cgi_module modules/mod_cgi.so` раскомментирована (без `#`).
- `AddHandler cgi-script .py` не добавлен. Повторите шаг 5.3.
- Apache не перезапущен после изменений. Выполните `httpd.exe -k restart`.

### Apache не запускается
- Проверьте, не занят ли порт 80 другим приложением (Skype, IIS):

```cmd
netstat -an | findstr :80
```

- Если порт занят, можно изменить порт Apache в `httpd.conf`:

```apache
Listen 8080
```

Тогда приложение будет доступно по адресу `http://localhost:8080/app.py`.
