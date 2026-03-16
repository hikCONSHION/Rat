# -*- coding: utf-8 -*-

"""
===============================================================================
WiFi Password Recovery Tool (Legitimate Use Only)
===============================================================================

Данный инструмент предназначен ТОЛЬКО для восстановления сохранённых Wi-Fi
паролей на СОБСТВЕННОМ компьютере пользователя.

Скрипт использует стандартную системную утилиту Windows "netsh" и читает
уже сохранённые профили Wi-Fi. Он НЕ выполняет взлом сетей и НЕ перехватывает
трафик.

Используйте только на собственном оборудовании.
===============================================================================
"""

import subprocess
import ctypes
import os
import sys
import json
import csv
from datetime import datetime


# -----------------------------------------------------------------------------
# Проверка прав администратора
# -----------------------------------------------------------------------------
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


# -----------------------------------------------------------------------------
# Автоматический перезапуск с правами администратора
# -----------------------------------------------------------------------------
def relaunch_as_admin():
    print("Перезапуск с правами администратора...")
    ctypes.windll.shell32.ShellExecuteW(
        None,
        "runas",
        sys.executable,
        " ".join(sys.argv),
        None,
        1
    )
    sys.exit()


# -----------------------------------------------------------------------------
# Выполнение команд Windows
# -----------------------------------------------------------------------------
def run_command(command):

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="cp866",
        errors="ignore",
        shell=True
    )

    return result.stdout


# -----------------------------------------------------------------------------
# Получение списка Wi-Fi профилей
# -----------------------------------------------------------------------------
def get_profiles():

    output = run_command("netsh wlan show profiles")

    profiles = []

    for line in output.split("\n"):

        if ":" in line and (
            "All User Profile" in line
            or "Все профили пользователей" in line
        ):

            profile = line.split(":")[1].strip()
            profiles.append(profile)

    return profiles


# -----------------------------------------------------------------------------
# Получение данных профиля
# -----------------------------------------------------------------------------
def get_profile_data(profile):

    output = run_command(f'netsh wlan show profile name="{profile}" key=clear')

    security = ""
    cipher = ""
    password = ""
    connection = ""

    for line in output.split("\n"):

        line = line.strip()

        if "Authentication" in line or "Аутентификация" in line:
            security = line.split(":")[1].strip()

        if "Cipher" in line or "Шифр" in line:
            cipher = line.split(":")[1].strip()

        if "Connection mode" in line or "Режим подключения" in line:
            connection = line.split(":")[1].strip()

        if "Key Content" in line or "Содержимое ключа" in line:
            password = line.split(":")[1].strip()

    if not password:
        password = "Нет / Открытая сеть"

    return {
        "ssid": profile,
        "security": security,
        "cipher": cipher,
        "connection": connection,
        "password": password
    }


# -----------------------------------------------------------------------------
# Сохранение TXT отчёта
# -----------------------------------------------------------------------------
def save_txt(data, path):

    with open(path, "w", encoding="utf-8") as f:

        f.write("WiFi Password Report\n")
        f.write("=" * 60 + "\n")
        f.write(f"Дата: {datetime.now()}\n\n")

        for item in data:

            f.write(f"SSID: {item['ssid']}\n")
            f.write(f"Security: {item['security']}\n")
            f.write(f"Cipher: {item['cipher']}\n")
            f.write(f"Connection: {item['connection']}\n")
            f.write(f"Password: {item['password']}\n")
            f.write("-" * 50 + "\n")


# -----------------------------------------------------------------------------
# CSV (Excel)
# -----------------------------------------------------------------------------
def save_csv(data, path):

    with open(path, "w", newline="", encoding="utf-8") as f:

        writer = csv.writer(f)

        writer.writerow([
            "SSID",
            "Security",
            "Cipher",
            "Connection",
            "Password"
        ])

        for item in data:
            writer.writerow([
                item["ssid"],
                item["security"],
                item["cipher"],
                item["connection"],
                item["password"]
            ])


# -----------------------------------------------------------------------------
# JSON
# -----------------------------------------------------------------------------
def save_json(data, path):

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


# -----------------------------------------------------------------------------
# MAIN
# -----------------------------------------------------------------------------
def main():

    if not is_admin():
        relaunch_as_admin()

    print("\nWiFi Recovery Tool\n")

    profiles = get_profiles()

    if not profiles:
        print("Wi-Fi профили не найдены.")
        return

    print(f"Найдено профилей: {len(profiles)}\n")

    results = []

    for p in profiles:

        print(f"Обработка: {p}")

        data = get_profile_data(p)
        results.append(data)

    script_dir = os.path.dirname(os.path.abspath(__file__))

    txt_file = os.path.join(script_dir, "wifi_passwords.txt")
    csv_file = os.path.join(script_dir, "wifi_passwords.csv")
    json_file = os.path.join(script_dir, "wifi_passwords.json")

    try:

        save_txt(results, txt_file)
        save_csv(results, csv_file)
        save_json(results, json_file)

        print("\nГотово!")
        print(f"\nTXT : {txt_file}")
        print(f"CSV : {csv_file}")
        print(f"JSON: {json_file}")

    except Exception as e:

        print("\nОшибка записи файлов:")
        print(e)


# -----------------------------------------------------------------------------

if __name__ == "__main__":
    main()