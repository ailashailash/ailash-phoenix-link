import sqlite3, time
from config import DB_PATH

def connect_db():
    c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; return c

def init_db():
    with connect_db() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS pairings(id TEXT PRIMARY KEY,name TEXT,kind TEXT,ua TEXT,ip TEXT,token_hash TEXT,created REAL,last_seen REAL,approved INTEGER DEFAULT 0,revoked INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS transfers(id TEXT PRIMARY KEY,device_id TEXT,name TEXT,size INTEGER,done INTEGER,status TEXT,created REAL);''')

def pending():
    with connect_db() as c: return [dict(x) for x in c.execute('SELECT id,name,kind,ua,ip,created FROM pairings WHERE approved=0 AND revoked=0 ORDER BY created DESC')]
def all_devices():
    with connect_db() as c: return [dict(x) for x in c.execute('SELECT id,name,kind,ua,ip,created,last_seen,approved FROM pairings WHERE approved=1 AND revoked=0 ORDER BY last_seen DESC')]
def create_pair(id,name,kind,ua,ip,token_hash):
    now=time.time()
    with connect_db() as c: c.execute('INSERT INTO pairings VALUES(?,?,?,?,?,?,?,?,0,0)',(id,name,kind,ua,ip,token_hash,now,now))
def approve(id):
    with connect_db() as c: c.execute('UPDATE pairings SET approved=1 WHERE id=? AND revoked=0',(id,))
def get_pair(id):
    with connect_db() as c: return c.execute('SELECT * FROM pairings WHERE id=?',(id,)).fetchone()
def touch(id):
    with connect_db() as c: c.execute('UPDATE pairings SET last_seen=? WHERE id=?',(time.time(),id))
def revoke(id):
    with connect_db() as c: c.execute('UPDATE pairings SET revoked=1 WHERE id=?',(id,))
def rename(id,name):
    with connect_db() as c: c.execute('UPDATE pairings SET name=? WHERE id=?',(name[:64],id))
def add_transfer(id,device,name,size,done,status):
    with connect_db() as c: c.execute('INSERT OR REPLACE INTO transfers VALUES(?,?,?,?,?,?,?)',(id,device,name,size,done,status,time.time()))
def transfers():
    with connect_db() as c: return [dict(x) for x in c.execute('SELECT * FROM transfers ORDER BY created DESC LIMIT 100')]
