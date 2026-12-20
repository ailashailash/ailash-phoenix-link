import secrets, hashlib, hmac, time
from functools import wraps
from flask import request, jsonify, session
import sqlite3
from config import DB_PATH

def token(n=32): return secrets.token_urlsafe(n)
def digest(value): return hashlib.sha256(value.encode()).hexdigest()
def constant_equal(a,b): return hmac.compare_digest(str(a),str(b))
def require_device(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        device_id=session.get('device_id')
        if not device_id: return jsonify(error='Pair this device first'),401
        try:
            with sqlite3.connect(DB_PATH) as db:
                row=db.execute('SELECT approved,revoked FROM pairings WHERE id=?',(device_id,)).fetchone()
            if not row or not row[0] or row[1]:
                session.pop('device_id',None)
                return jsonify(error='Device access revoked; pair again'),403
        except sqlite3.Error:
            return jsonify(error='Authorization check unavailable'),503
        return fn(*args, **kwargs)
    return wrapped

def rate_limit(limit=12, window=60):
    buckets={}
    def deco(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            now=time.time(); key=(request.remote_addr,request.endpoint)
            hits=[t for t in buckets.get(key,[]) if now-t<window]
            if len(hits)>=limit: return jsonify(error='Too many attempts; try again later'),429
            hits.append(now); buckets[key]=hits
            return fn(*args, **kwargs)
        return wrapped
    return deco
