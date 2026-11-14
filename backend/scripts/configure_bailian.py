"""Configure the course endpoint locally without putting the key in shell history."""
import argparse
from getpass import getpass
from pathlib import Path

from dotenv import set_key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', default='qwen3.8-flash', help='Exact model ID allowed in the course announcement')
    args = parser.parse_args()
    key = getpass('Course group API key (hidden): ').strip()
    if not key.startswith('sk-sp-') or any(char.isspace() for char in key):
        raise SystemExit('Expected a token-plan group key without spaces. No configuration was written.')
    path = Path(__file__).resolve().parents[1] / '.env'
    path.touch(mode=0o600, exist_ok=True)
    path.chmod(0o600)
    settings = {'APP_AI_BASE_URL': 'https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1',
                'APP_AI_KEY': key, 'CURRICULUM_ANSWER_MODEL': args.model}
    if 'DATABASE_URL=' not in path.read_text(encoding='utf-8'):
        settings['DATABASE_URL'] = 'sqlite+aiosqlite:///./curriculum.db'
    for name, value in settings.items():
        set_key(str(path), name, value)
    print('Saved private backend/.env. Restart the backend. The API key has not been printed.')


if __name__ == '__main__':
    main()
