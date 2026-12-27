import os

from utils.files import normalize_path, read_text_file


def build_listing(root_dir, project_name, files):
    lines = [f'Листинг кода {project_name}', '']
    for path in files:
        try:
            rel = os.path.relpath(path, root_dir)
        except ValueError:
            rel = path
        rel_display = '\\' + rel.replace('/', '\\').lstrip('\\')
        content = read_text_file(path)
        if content is None:
            content = '(не удалось прочитать файл)'
        lines.append(f'Файл {rel_display}')
        lines.append('')
        lines.append(content.rstrip('\n'))
        lines.append('')
    return '\n'.join(lines)