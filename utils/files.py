import os


def read_text_file(path):
    for enc in ('utf-8', 'cp1251', 'latin-1'):
        try:
            with open(path, 'r', encoding=enc) as f:
                return f.read()
        except (UnicodeDecodeError, ValueError):
            continue
        except OSError:
            return None
    return None


def normalize_path(path):
    return os.path.normcase(os.path.normpath(os.path.abspath(path)))