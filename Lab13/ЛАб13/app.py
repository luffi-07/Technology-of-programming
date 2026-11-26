import json
import re
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

# Справочник стран, экстренных служб, операторов и регионов
COUNTRY_DATA = {
    "KZ": {
        "name": "Казахстан",
        "code": "+7",
        "example": "+7 701 123 45 67",
        "emergency": {
            "Пожарная служба (КЗ)": "+7 (727) 101",
            "Полиция (КЗ)": "+7 (727) 102",
            "Скорая помощь (КЗ)": "+7 (727) 103",
            "Служба спасения (КЗ)": "+7 (727) 112"
        },
        "operators": {
            "700": "ALTEL", "708": "ALTEL",
            "701": "Kcell / Activ", "702": "Kcell / Activ", "775": "Kcell / Activ", "778": "Kcell / Activ",
            "705": "Beeline", "771": "Beeline", "776": "Beeline", "777": "Beeline",
            "707": "Tele2", "747": "Tele2"
        },
        "regions": {
            "727": "г. Алматы",
            "717": "г. Астана",
            "725": "г. Шымкент / Туркестанская обл.",
            "721": "Карагандинская обл.",
            "713": "Актюбинская обл.",
            "712": "Атырауская обл.",
            "723": "Восточно-Казахстанская обл.",
            "726": "Жамбылская обл.",
            "711": "Западно-Казахстанская обл.",
            "716": "Акмолинская обл.",
            "714": "Костанайская обл.",
            "724": "Кызылординская обл.",
            "729": "Мангистауская обл.",
            "718": "Павлодарская обл.",
            "715": "Северо-Казахстанская обл."
        }
    },
    "RU": {
        "name": "Россия",
        "code": "+7",
        "example": "+7 916 123 45 67",
        "emergency": {
            "Пожарная служба (РФ)": "+7 (495) 101",
            "Полиция (РФ)": "+7 (495) 102",
            "Скорая помощь (РФ)": "+7 (495) 103",
            "Служба спасения (РФ)": "+7 (495) 112"
        },
        "operators": {
            "910": "МТС", "915": "МТС", "916": "МТС", "919": "МТС", "985": "МТС",
            "920": "МегаФон", "925": "МегаФон", "926": "МегаФон", "929": "МегаФон",
            "903": "Билайн", "905": "Билайн", "906": "Билайн", "909": "Билайн", "960": "Билайн",
            "900": "Tele2", "901": "Tele2", "902": "Tele2", "950": "Tele2", "999": "Yota"
        },
        "regions": {
            "495": "г. Москва", "499": "г. Москва",
            "812": "г. Санкт-Петербург",
            "343": "Свердловская обл. (Екатеринбург)",
            "383": "Новосибирская обл.",
            "843": "Республика Татарстан (Казань)",
            "861": "Краснодарский край",
            "831": "Нижегородская обл."
        }
    },
    "KG": {
        "name": "Кыргызстан",
        "code": "+996",
        "example": "+996 700 123 456",
        "emergency": {
            "Пожарная служба (КР)": "+996 (312) 101",
            "Полиция (КР)": "+996 (312) 102",
            "Скорая помощь (КР)": "+996 (312) 103",
            "Служба спасения (КР)": "+996 (312) 112"
        },
        "operators": {
            "700": "О!", "701": "О!", "702": "О!", "705": "О!", "500": "О!", "505": "О!",
            "770": "Beeline KG", "771": "Beeline KG", "772": "Beeline KG", "777": "Beeline KG", "220": "Beeline KG",
            "550": "MegaCom", "551": "MegaCom", "555": "MegaCom", "990": "MegaCom"
        },
        "regions": {
            "312": "г. Бишкек",
            "322": "г. Ош",
            "392": "Иссык-Кульская обл.",
            "372": "Джалал-Абадская обл.",
            "352": "Нарынская обл.",
            "342": "Таласская обл."
        }
    },
    "UZ": {
        "name": "Узбекистан",
        "code": "+998",
        "example": "+998 90 123 45 67",
        "emergency": {
            "Пожарная служба (УЗ)": "+998 (71) 101",
            "Полиция (УЗ)": "+998 (71) 102",
            "Скорая помощь (УЗ)": "+998 (71) 103",
            "Служба спасения (УЗ)": "+998 (71) 112"
        },
        "operators": {
            "90": "Beeline UZ", "91": "Beeline UZ",
            "93": "Ucell", "94": "Ucell", "50": "Ucell",
            "95": "Uzmobile", "99": "Uzmobile", "77": "Uzmobile",
            "97": "Mobiuz", "88": "Mobiuz",
            "33": "Humans"
        },
        "regions": {
            "71": "г. Ташкент",
            "66": "Самаркандская обл.",
            "65": "Бухарская обл.",
            "74": "Андижанская обл.",
            "73": "Ферганская обл.",
            "62": "Хорезмская обл."
        }
    }
}


def clean_digits(phone: str) -> str:
    return re.sub(r"\D", "", phone)


def analyze_phone(phone: str) -> dict:
    digits = clean_digits(phone)
    info = {
        "country": "Не определена",
        "country_code": None,
        "operator": "Не определен",
        "region": "Не определен"
    }
    if not digits:
        return info

    if digits.startswith("998") and len(digits) >= 5:
        info["country"] = "Узбекистан"
        info["country_code"] = "UZ"
        prefix = digits[3:5]
        info["operator"] = COUNTRY_DATA["UZ"]["operators"].get(prefix, "Не определен")
        info["region"] = COUNTRY_DATA["UZ"]["regions"].get(prefix, "Не определен")
        return info

    if digits.startswith("996") and len(digits) >= 6:
        info["country"] = "Кыргызстан"
        info["country_code"] = "KG"
        prefix = digits[3:6]
        info["operator"] = COUNTRY_DATA["KG"]["operators"].get(prefix, "Не определен")
        info["region"] = COUNTRY_DATA["KG"]["regions"].get(prefix, "Не определен")
        return info

    if (digits.startswith("7") or digits.startswith("8")) and len(digits) >= 4:
        prefix = digits[1:4]
        if prefix in COUNTRY_DATA["KZ"]["operators"]:
            info["country"] = "Казахстан"
            info["country_code"] = "KZ"
            info["operator"] = COUNTRY_DATA["KZ"]["operators"][prefix]
            return info
        if prefix in COUNTRY_DATA["KZ"]["regions"]:
            info["country"] = "Казахстан"
            info["country_code"] = "KZ"
            info["region"] = COUNTRY_DATA["KZ"]["regions"][prefix]
            return info
        if prefix in COUNTRY_DATA["RU"]["operators"]:
            info["country"] = "Россия"
            info["country_code"] = "RU"
            info["operator"] = COUNTRY_DATA["RU"]["operators"][prefix]
            return info
        if prefix in COUNTRY_DATA["RU"]["regions"]:
            info["country"] = "Россия"
            info["country_code"] = "RU"
            info["region"] = COUNTRY_DATA["RU"]["regions"][prefix]
            return info

        if prefix.startswith("7"):
            info["country"] = "Казахстан"
            info["country_code"] = "KZ"
        elif prefix.startswith("9"):
            info["country"] = "Россия"
            info["country_code"] = "RU"

    return info


class PhoneBook:
    """Телефонная книга на основе вложенного словаря (dict)."""

    def __init__(self):
        self.contacts = {}
        self._load_emergency_services()

    def _load_emergency_services(self):
        for c_code, c_info in COUNTRY_DATA.items():
            for service_name, phone in c_info["emergency"].items():
                self.contacts[service_name] = {
                    "phone": phone,
                    "country": c_info["name"],
                    "country_code": c_code,
                    "operator": "Экстренная служба",
                    "region": "Общегосударственный / Городской",
                    "protected": True
                }

    def add_contact(self, name: str, phone: str) -> tuple[bool, str]:
        name = name.strip()
        phone = phone.strip()
        if not name or not phone:
            return False, "Ошибка: имя и телефон не могут быть пустыми."
        if len(clean_digits(phone)) < 5:
            return False, "Ошибка: номер телефона слишком короткий."
        if name in self.contacts:
            if self.contacts[name]["protected"]:
                return False, f"ЗАПРЕЩЕНО: '{name}' — обязательная экстренная служба."
            return False, f"Ошибка: контакт '{name}' уже существует."

        meta = analyze_phone(phone)
        self.contacts[name] = {
            "phone": phone,
            "country": meta["country"],
            "country_code": meta["country_code"],
            "operator": meta["operator"],
            "region": meta["region"],
            "protected": False
        }
        return True, f"Контакт '{name}' успешно добавлен."

    def update_contact(self, name: str, new_phone: str) -> tuple[bool, str]:
        name = name.strip()
        new_phone = new_phone.strip()
        if name not in self.contacts:
            return False, f"Ошибка: контакт '{name}' не найден."
        if self.contacts[name]["protected"]:
            return False, f"ЗАПРЕЩЕНО: контакт '{name}' является обязательной экстренной службой и защищен от изменений!"
        if len(clean_digits(new_phone)) < 5:
            return False, "Ошибка: новый номер телефона слишком короткий."

        meta = analyze_phone(new_phone)
        self.contacts[name].update({
            "phone": new_phone,
            "country": meta["country"],
            "country_code": meta["country_code"],
            "operator": meta["operator"],
            "region": meta["region"]
        })
        return True, f"Номер контакта '{name}' обновлен."

    def delete_contact(self, name: str) -> tuple[bool, str]:
        name = name.strip()
        if name not in self.contacts:
            return False, f"Ошибка: контакт '{name}' не найден."
        if self.contacts[name]["protected"]:
            return False, f"ЗАПРЕЩЕНО: контакт '{name}' является обязательной экстренной службой и не может быть удален!"
        del self.contacts[name]
        return True, f"Контакт '{name}' удален."


PHONE_BOOK = PhoneBook()
PHONE_BOOK.add_contact("Алан Тулегенов", "+7 701 555 12 34")
PHONE_BOOK.add_contact("Офис Алматы", "+7 727 250 10 20")
PHONE_BOOK.add_contact("Иван Смирнов", "+7 916 444 22 11")
PHONE_BOOK.add_contact("Бекзат Алиев", "+996 700 888 999")
PHONE_BOOK.add_contact("Шерзод Каримов", "+998 90 333 44 55")


class RequestHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, payload: dict):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            with open("templates/index.html", "rb") as f:
                html = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        elif parsed.path == "/api/contacts":
            self._send_json(200, {
                "contacts": PHONE_BOOK.contacts,
                "countries": COUNTRY_DATA
            })
        else:
            self.send_error(404)

    def do_POST(self):
        parsed = urlparse(self.path)
        content_len = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(content_len).decode("utf-8")) if content_len else {}

        if parsed.path == "/api/add":
            ok, msg = PHONE_BOOK.add_contact(body.get("name", ""), body.get("phone", ""))
            self._send_json(200 if ok else 400, {"ok": ok, "message": msg, "contacts": PHONE_BOOK.contacts})
        elif parsed.path == "/api/update":
            ok, msg = PHONE_BOOK.update_contact(body.get("name", ""), body.get("phone", ""))
            self._send_json(200 if ok else 400, {"ok": ok, "message": msg, "contacts": PHONE_BOOK.contacts})
        elif parsed.path == "/api/delete":
            ok, msg = PHONE_BOOK.delete_contact(body.get("name", ""))
            self._send_json(200 if ok else 400, {"ok": ok, "message": msg, "contacts": PHONE_BOOK.contacts})
        elif parsed.path == "/api/analyze":
            meta = analyze_phone(body.get("phone", ""))
            self._send_json(200, meta)
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        # Тихий лог в консоль PyCharm
        pass


def main():
    host = "127.0.0.1"
    port = 8080
    server = HTTPServer((host, port), RequestHandler)
    url = f"http://{host}:{port}"
    print("=" * 60)
    print(f"Сервер телефонной книги запущен: {url}")
    print("Браузер откроется автоматически. Для остановки нажмите Stop в PyCharm.")
    print("=" * 60)
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Сервер остановлен.")
        server.server_close()


if __name__ == "__main__":
    main()
