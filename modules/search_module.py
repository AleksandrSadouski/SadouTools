import os
from collections import defaultdict

from utils.files import read_text_file


def search_in_file(path, word):
    content = read_text_file(path)
    if content is None:
        return None

    matches = []
    for lineno, line in enumerate(content.splitlines(), start=1):
        count = line.count(word)
        if count > 0:
            matches.append((lineno, count, line))
    return matches


def build_search_report(root_dir, word, files):
    header = f'Поиск слова {word}'
    if root_dir:
        header += f' в {root_dir}'

    lines = [header, '']
    total_matches = 0

    for path in files:
        if root_dir:
            try:
                rel = os.path.relpath(path, root_dir)
            except ValueError:
                rel = path
            display = '\\' + rel.replace('/', '\\').lstrip('\\')
        else:
            display = path

        matches = search_in_file(path, word)
        if not matches:
            continue

        lines.append(f'Файл {display}')
        for lineno, count, text in matches:
            if count > 1:
                lines.append(f'{lineno}({count}): {text}')
            else:
                lines.append(f'{lineno}: {text}')
            total_matches += count
        lines.append('')

    return '\n'.join(lines).rstrip('\n'), total_matches