"""Тесты проверки и поиска путей."""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from main import find_paths, is_windows_path, main, search_file


class PathTests(unittest.TestCase):
    def test_drive_paths(self):
        for value in (r"C:\file.txt", r"d:\logs\2026\report.csv",
                      r"C:\Program Files\Мой файл.txt", r"D:\README",
                      r"C:\.gitignore", r"C:\COM10.txt"):
            with self.subTest(value=value):
                self.assertTrue(is_windows_path(value))

    def test_unc_paths(self):
        for value in (r"\\server\share\folder\report.txt",
                      r"\\192.168.1.1\share\README",
                      r"\\server.example\Общая папка\отчёт.txt"):
            with self.subTest(value=value):
                self.assertTrue(is_windows_path(value))

    def test_relative_paths_and_roots(self):
        for value in ("", r"folder\file.txt", r"C:file.txt", r"\file.txt",
                      "C:\\", r"\\server\share", r"1:\file.txt",
                      r"smb://server/share/file.txt"):
            with self.subTest(value=value):
                self.assertFalse(is_windows_path(value))

    def test_forbidden_characters(self):
        for char in '<>:"/|?*\t\n\x00':
            with self.subTest(char=char):
                self.assertFalse(is_windows_path(f"C:\\a{char}b.txt"))

    def test_reserved_names(self):
        for value in (r"C:\NUL", r"C:\aux.txt", r"C:\CON .txt",
                      r"C:\LPT1\file.txt", r"C:\com¹.log",
                      r"\\host\share\PRN.txt"):
            with self.subTest(value=value):
                self.assertFalse(is_windows_path(value))

    def test_invalid_components(self):
        for value in (r"C:\folder.\file.txt", "C:\\file.txt ",
                      r"C:\folder\..\file.txt", r"C:\folder\.\file.txt",
                      r"C:\folder\\file.txt", "C:\\folder\\",
                      r"\\?\C:\file.txt", r"\\.\COM1", "C:\\file."):
            with self.subTest(value=value):
                self.assertFalse(is_windows_path(value))

    def test_find_paths_in_text(self):
        text = (
            'Файлы: C:\\logs\\one.txt "\\\\server\\share\\мой файл.txt"\n'
            'D:\\Program Files\\README\n'
            'Строка без путей'
        )
        self.assertEqual(find_paths(text), [
            r"C:\logs\one.txt", r"\\server\share\мой файл.txt",
            r"D:\Program Files\README",
        ])

    def test_search_rejects_invalid_candidates(self):
        text = r'C:\good.txt?bad C:\NUL.txt "C:\bad|folder\file.txt"'
        self.assertEqual(find_paths(text), [])

    def test_preserves_order_and_repetitions(self):
        paths = [r"D:\b.txt", r"C:\a.txt", r"D:\b.txt"]
        self.assertEqual(find_paths(" ".join(paths)), paths)

    def test_utf8_file(self):
        with TemporaryDirectory() as folder:
            filename = Path(folder) / "input.txt"
            filename.write_text(r"C:\Папка\файл.txt", encoding="utf-8-sig")
            self.assertEqual(search_file(str(filename)), [r"C:\Папка\файл.txt"])

    def test_missing_file(self):
        with TemporaryDirectory() as folder:
            with self.assertRaises(FileNotFoundError):
                search_file(str(Path(folder) / "missing.txt"))

    def test_console_continues_after_error(self):
        with TemporaryDirectory() as folder:
            filename = Path(folder) / "input.txt"
            filename.write_text(r"D:\readme.txt", encoding="utf-8")
            missing = str(Path(folder) / "missing.txt")
            entries = ["?", "1", r"C:relative", "1", r"C:\a.txt",
                       "2", missing, "2", str(filename), "0"]
            with patch("builtins.input", side_effect=entries):
                with redirect_stdout(StringIO()) as output:
                    main()
        text = output.getvalue()
        self.assertIn("Выберите 0, 1 или 2.", text)
        self.assertIn("Некорректный путь.", text)
        self.assertIn("Корректный путь.", text)
        self.assertIn("Не удалось прочитать файл", text)
        self.assertIn(r"D:\readme.txt", text)

    def test_console_eof(self):
        with patch("builtins.input", side_effect=EOFError):
            with redirect_stdout(StringIO()):
                self.assertIsNone(main())


if __name__ == "__main__":
    unittest.main()
