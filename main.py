"""Проверка и поиск полных путей Windows."""

import re
from pathlib import Path

# Зарезервированные имена запрещены даже с расширением.
DEVICE = r"(?i:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])"
NAME = (
    rf"(?!{DEVICE} *(?:[.\\]|$))"
    r'[^<>:"/\\|?*\x00-\x1f]*[^<>:"/\\|?*\x00-\x1f. ]'
)
HOST = r"[\w-]+(?:\.[\w-]+)*"
ROOT = rf"(?:[A-Za-z]:\\|\\\\{HOST}\\{NAME}\\)"
WINDOWS_PATH = re.compile(rf"{ROOT}(?:{NAME}\\)*{NAME}")

# Кандидаты извлекаются целиком, чтобы не принять часть ошибочного пути.
CANDIDATE = re.compile(
    r'"([^"\r\n]*)"|(?<![\w:/\\])((?:[A-Za-z]:\\|\\\\)[^\s"]*)'
)


def is_windows_path(value: str) -> bool:
    return WINDOWS_PATH.fullmatch(value) is not None


def find_paths(text: str) -> list[str]:
    paths = []
    for line in text.splitlines():
        # Путь с пробелами можно записать отдельно на строке.
        value = line.strip()
        if is_windows_path(value):
            paths.append(value)
            continue
        for match in CANDIDATE.finditer(line):
            candidate = match[1] if match[1] is not None else match[2]
            if is_windows_path(candidate):
                paths.append(candidate)
    return paths


def search_file(filename: str) -> list[str]:
    text = Path(filename).read_text(encoding="utf-8-sig")
    return find_paths(text)


def main() -> None:
    print("1 — проверить путь")
    print("2 — найти пути в текстовом файле")
    print("0 — выход")
    while True:
        try:
            choice = input("Действие: ").strip()
            if choice == "0":
                return
            if choice == "1":
                value = input("Введите путь: ")
                print("Корректный путь." if is_windows_path(value)
                      else "Некорректный путь.")
            elif choice == "2":
                filename = input("Имя текстового файла: ").strip().strip('"')
                try:
                    paths = search_file(filename)
                except (OSError, UnicodeError, ValueError) as error:
                    print(f"Не удалось прочитать файл: {error}")
                    continue
                print(f"Найдено путей: {len(paths)}")
                for path in paths:
                    print(path)
            else:
                print("Выберите 0, 1 или 2.")
        except (EOFError, KeyboardInterrupt):
            print()
            return


if __name__ == "__main__":
    main()
