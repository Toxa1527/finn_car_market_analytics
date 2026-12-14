#auto_runner.py

from datetime import datetime
import subprocess
import json
import time
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
RUN_SCRIPT_PATH = os.path.join(BASE_DIR, "run.py")
PID_PATH = os.path.join(BASE_DIR, "runner.pid")


def save_config(data):
    tmp = f"{CONFIG_PATH}.{os.getpid()}.tmp"

    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    os.replace(tmp, CONFIG_PATH)


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def set_running_status(config):
    config["status"] = "running"
    config["progress"] = 0
    config["time_left_seconds"] = 0

    save_config(config)


def set_sleeping_status(config, time_left):
    config["status"] = "sleeping"
    config["progress"] = 0
    config["time_left_seconds"] = time_left

    save_config(config)


def run_parser():
    process = subprocess.Popen(
        [sys.executable, RUN_SCRIPT_PATH],
        start_new_session=True
    )

    process.wait()


with open(PID_PATH, "w") as f:
    f.write(str(os.getpid()))

print(
    f"[{datetime.now().strftime('%H:%M:%S')}] "
    "Фоновый планировщик автозапуска запущен..."
)

def execute_parsing_cycle(
    config,
    interval_minutes,
    max_pages
):

        print(
            f"\n[{datetime.now().strftime('%H:%M:%S')}] "
            f"Таймер сработал. Запуск на {max_pages} стр..."
        )

        set_running_status(config)

        run_parser()

        config["progress"] = 100
        save_config(config)

        time.sleep(1)

        return interval_minutes *60

time_left_seconds = -1


while True:
    if os.path.exists(CONFIG_PATH):
        try:
            config = load_config()

            mode = config.get("mode", "manual")
            interval_minutes = config.get("interval_minutes", 5)
            max_pages = config.get("max_pages", 3)

            if mode == "auto":

                if time_left_seconds < 0:
                    time_left_seconds = interval_minutes * 60

                    set_sleeping_status(
                        config,
                        time_left_seconds
                    )

                elif time_left_seconds == 0:

                    time_left_seconds = execute_parsing_cycle(
                        config,
                        interval_minutes,
                        max_pages
                    )

                    set_sleeping_status(
                        config,
                        time_left_seconds
                    )

                    print(
                        f"[{datetime.now().strftime('%H:%M:%S')}] "
                        f"Фоновый парсинг завершен. "
                        f"Таймер поставлен на {interval_minutes} мин.\n"
                    )

                else:
                    time_left_seconds -= 1

                    set_sleeping_status(
                        config,
                        max(0, time_left_seconds)
                    )

            elif mode == "manual":
                time_left_seconds = -1

        except Exception as e:
            print(f"[ERROR] Ошибка планировщика... {e}")

    time.sleep(1)
