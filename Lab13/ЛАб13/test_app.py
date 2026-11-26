import unittest
from app import PhoneBook


class TestPhoneBook(unittest.TestCase):
    def setUp(self):
        self.pb = PhoneBook()

    def test_1_normal_add_and_search(self):
        """Тест 1: Обычный сценарий — добавление контактов разных стран и поиск по имени."""
        ok1, _ = self.pb.add_contact("Алия", "+7 701 111 22 33")
        ok2, _ = self.pb.add_contact("Дмитрий", "+7 916 222 33 44")
        ok3, _ = self.pb.add_contact("Азамат", "+996 700 333 444")
        ok4, _ = self.pb.add_contact("Рустам", "+998 90 444 55 66")
        self.assertTrue(all([ok1, ok2, ok3, ok4]))

        found = self.pb.find_by_name("алия")
        self.assertIn("Алия", found)
        self.assertEqual(found["Алия"]["operator"], "Kcell / Activ")
        self.assertEqual(found["Алия"]["country"], "Казахстан")

    def test_2_emergency_services_protection(self):
        """Тест 2: Защита обязательных экстренных служб от удаления и изменения."""
        # Проверяем наличие обязательных служб
        self.assertIn("Полиция (КЗ)", self.pb.contacts)
        self.assertIn("Скорая помощь (КЗ)", self.pb.contacts)
        self.assertIn("Пожарная служба (КЗ)", self.pb.contacts)
        self.assertIn("Служба спасения (КЗ)", self.pb.contacts)

        # Попытка удаления
        ok_del, msg_del = self.pb.delete_contact("Полиция (КЗ)")
        self.assertFalse(ok_del)
        self.assertIn("ЗАПРЕЩЕНО", msg_del)
        self.assertIn("Полиция (КЗ)", self.pb.contacts)

        # Попытка изменения
        ok_upd, msg_upd = self.pb.update_contact("Скорая помощь (КЗ)", "+7 701 000 00 00")
        self.assertFalse(ok_upd)
        self.assertIn("ЗАПРЕЩЕНО", msg_upd)
        self.assertEqual(self.pb.contacts["Скорая помощь (КЗ)"]["phone"], "+7 (727) 103")

    def test_3_duplicate_contact(self):
        """Тест 3: Попытка добавления дубликата контакта."""
        self.pb.add_contact("Дамир", "+7 705 999 88 77")
        ok, msg = self.pb.add_contact("Дамир", "+7 777 111 22 33")
        self.assertFalse(ok)
        self.assertIn("уже существует", msg)

    def test_4_search_by_operator_and_region(self):
        """Тест 4: Поиск по мобильному оператору и по региону."""
        self.pb.add_contact("Офис Алматы", "+7 727 250 00 00")
        self.pb.add_contact("Тимур", "+7 705 123 45 67")
        self.pb.add_contact("Сергей", "+7 916 765 43 21")
        self.pb.add_contact("Марат", "+996 700 555 666")
        self.pb.add_contact("Фарход", "+998 93 777 88 99")

        beeline_res = self.pb.find_by_operator("Beeline")
        self.assertIn("Тимур", beeline_res)

        mts_res = self.pb.find_by_operator("МТС")
        self.assertIn("Сергей", mts_res)

        ucell_res = self.pb.find_by_operator("Ucell")
        self.assertIn("Фарход", ucell_res)

        almaty_res = self.pb.find_by_region("Алматы")
        self.assertIn("Офис Алматы", almaty_res)

    def test_5_non_existent_and_empty_edge_cases(self):
        """Тест 5: Удаление/поиск отсутствующего элемента и пустые/некорректные данные."""
        ok_del, _ = self.pb.delete_contact("Несуществующий Контакт")
        self.assertFalse(ok_del)

        self.assertEqual(self.pb.find_by_name("Несуществующий"), {})
        self.assertEqual(self.pb.find_by_name(""), {})

        ok_add, _ = self.pb.add_contact("", "+7 701 123 45 67")
        self.assertFalse(ok_add)

        ok_short, _ = self.pb.add_contact("Тест", "123")
        self.assertFalse(ok_short)


if __name__ == "__main__":
    unittest.main(verbosity=2)
