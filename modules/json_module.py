import json


def extract_text_from_block(block):
    text = block.get('text')
    if isinstance(text, str):
        return text
    if isinstance(text, list):
        parts = []
        for item in text:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and 'text' in item:
                parts.append(item['text'])
        return ''.join(parts)
    return ''


def parse_json_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    texts = []
    for msg in data.get('messages', []):
        t = extract_text_from_block(msg).strip()
        if t:
            texts.append(t)
    return texts


def save_texts(texts, path, separator='_____'):
    with open(path, 'w', encoding='utf-8') as f:
        for i, t in enumerate(texts):
            if i > 0:
                f.write(f'\n{separator}\n\n')
            f.write(t)