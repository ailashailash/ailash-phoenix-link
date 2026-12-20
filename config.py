from pathlib import Path
import os
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get('PHOENIX_DATA_DIR', BASE_DIR))
STORAGE_DIR = DATA_DIR / 'storage'
DB_PATH = DATA_DIR / 'database' / 'phoenix.db'
LOG_DIR = DATA_DIR / 'logs'
HOST = os.environ.get('PHOENIX_HOST', '0.0.0.0')
PORT = int(os.environ.get('PHOENIX_PORT', '8765'))
MAX_UPLOAD = 8 * 1024 * 1024 * 1024
CHUNK_SIZE = 4 * 1024 * 1024
SECRET_FILE = DATA_DIR / 'database' / '.secret'
for p in (STORAGE_DIR, DB_PATH.parent, LOG_DIR): p.mkdir(parents=True, exist_ok=True)
