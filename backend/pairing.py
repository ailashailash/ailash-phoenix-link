import uuid, time
from backend import devices
from backend.security import token,digest
_sessions={}
def new_session():
    code=token(24); sid=uuid.uuid4().hex
    _sessions[sid]={'code_hash':digest(code),'expires':time.time()+300}
    return sid,code
def start_pair(sid,code,name,kind,ua,ip):
    item=_sessions.get(sid)
    if not item or item['expires']<time.time() or digest(code)!=item['code_hash']: return None
    did=uuid.uuid4().hex; secret=token(32)
    devices.create_pair(did,name,kind,ua,ip,digest(secret))
    _sessions[sid]['device_id']=did; _sessions[sid]['device_secret']=secret
    return did,secret
def get_pair_secret(sid):
    x=_sessions.get(sid); return x and x.get('device_id'), x and x.get('device_secret')
def expire(sid): _sessions.pop(sid,None)
