import os, time, uuid, secrets, hashlib, mimetypes
from pathlib import Path
from flask import Flask, render_template, request, jsonify, session, send_file, abort, redirect, url_for
from werkzeug.utils import secure_filename
from config import HOST,PORT,STORAGE_DIR,MAX_UPLOAD,SECRET_FILE
from backend import devices, pairing, file_manager
from backend.network import lan_ip,interfaces
from backend.security import rate_limit,require_device,digest,constant_equal
from backend.transfer_engine import accept_chunk

if SECRET_FILE.exists(): SECRET=SECRET_FILE.read_text().strip()
else:
    SECRET=secrets.token_hex(32); SECRET_FILE.write_text(SECRET); SECRET_FILE.chmod(0o600)
app=Flask(__name__,template_folder='frontend/templates',static_folder='frontend/static')
app.secret_key=SECRET; app.config.update(MAX_CONTENT_LENGTH=MAX_UPLOAD,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',SESSION_COOKIE_SECURE=True,PERMANENT_SESSION_LIFETIME=3600)
devices.init_db()

def desktop_only(): return session.get('desktop_ok') is True
def auth_desktop(): return desktop_only() and constant_equal(session.get('csrf',''),request.headers.get('X-CSRF-Token',''))
@app.after_request
def headers(r):
    r.headers['X-Content-Type-Options']='nosniff'; r.headers['X-Frame-Options']='DENY'; r.headers['Referrer-Policy']='no-referrer'; r.headers['Cache-Control']='no-store'
    r.headers['Content-Security-Policy']="default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; media-src 'self' blob:"
    return r
@app.route('/')
def home():
    if not desktop_only(): return redirect(url_for('login'))
    sid,code=pairing.new_session(); session['pair_sid']=sid; session['pair_code']=code; session['csrf']=secrets.token_urlsafe(24)
    pair_url=f"https://{lan_ip()}:{PORT}/pair/{sid}?code={code}"
    try:
        import qrcode,io,base64
        img=qrcode.make(pair_url); buf=io.BytesIO(); img.save(buf,format='PNG'); qr=base64.b64encode(buf.getvalue()).decode()
    except Exception: qr=''
    return render_template('dashboard.html',ip=lan_ip(),port=PORT,qr=qr,pair_url=pair_url,csrf=session['csrf'])
@app.route('/login',methods=['GET','POST'])
@rate_limit(8,60)
def login():
    if request.method=='POST':
        pin=request.form.get('pin','')
        if constant_equal(digest(pin),app.config['PIN_HASH']):
            session.clear(); session['desktop_ok']=True; return redirect('/')
        return render_template('login.html',error='Incorrect PIN')
    return render_template('login.html',error='')
@app.route('/pair/<sid>')
def pair_page(sid):
    return render_template('pair.html',sid=sid,code=request.args.get('code',''))
@app.post('/api/pair/request')
@rate_limit(6,60)
def pair_request():
    d=request.get_json(force=True); sid=d.get('sid',''); code=d.get('code','')
    result=pairing.start_pair(sid,code,d.get('name','Unknown device'),d.get('kind','Device'),request.user_agent.string,request.remote_addr)
    if not result: return jsonify(error='Pairing code expired or invalid'),403
    did,secret=result
    return jsonify(device_id=did,device_secret=secret,message='Waiting for approval on Kali')
@app.get('/api/pair/status/<did>')
def pair_status(did):
    row=devices.get_pair(did)
    if not row or row['revoked']: return jsonify(status='denied'),403
    if row['approved']:
        session['device_id']=did; session.permanent=True; devices.touch(did)
        return jsonify(status='approved')
    return jsonify(status='pending')
@app.post('/api/approve/<did>')
def approve(did):
    if not auth_desktop(): return jsonify(error='Unauthorized'),401
    devices.approve(did); return jsonify(ok=True)
@app.get('/api/state')
def state():
    if not desktop_only(): return jsonify(error='Unauthorized'),401
    return jsonify(devices=devices.all_devices(),pending=devices.pending(),transfers=devices.transfers(),interfaces=interfaces())
@app.post('/api/revoke/<did>')
def revoke(did):
    if not auth_desktop(): return jsonify(error='Unauthorized'),401
    devices.revoke(did); return jsonify(ok=True)
@app.post('/api/rename/<did>')
def rename_device(did):
    if not auth_desktop(): return jsonify(error='Unauthorized'),401
    devices.rename(did,request.json.get('name','Device')); return jsonify(ok=True)
@app.get('/api/files')
@require_device
def files():
    try: return jsonify(items=file_manager.listing(request.args.get('path','')))
    except ValueError as e: return jsonify(error=str(e)),400
@app.post('/api/folder')
@require_device
def folder():
    d=request.json
    try: return jsonify(name=file_manager.create_folder(d.get('path',''),d.get('name','')))
    except (ValueError,FileExistsError) as e: return jsonify(error=str(e)),400
@app.post('/api/upload/chunk')
@require_device
def upload_chunk():
    f=request.files.get('chunk'); d=request.form
    if not f: return jsonify(error='Missing chunk'),400
    try:
        result=accept_chunk(session['device_id'],d['upload_id'],int(d['index']),int(d['total']),d['filename'],d.get('path',''),f.read())
        return jsonify(result)
    except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/download')
@require_device
def download():
    try: p=file_manager.safe_path(request.args.get('path',''))
    except ValueError: abort(403)
    if not p.is_file(): abort(404)
    return send_file(p,as_attachment=True,download_name=p.name,conditional=True)
@app.post('/api/delete')
@require_device
def delete():
    try: file_manager.delete(request.json.get('path','')); return jsonify(ok=True)
    except Exception as e: return jsonify(error=str(e)),400
@app.post('/api/rename-file')
@require_device
def rename_file():
    try: return jsonify(path=file_manager.rename(request.json.get('path',''),request.json.get('name','')))
    except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/clipboard')
@require_device
def get_clipboard(): return jsonify(text=session.get('clipboard',''))
@app.post('/api/clipboard')
@require_device
def set_clipboard():
    text=request.json.get('text','')
    if len(text)>100000: return jsonify(error='Clipboard text too large'),413
    session['clipboard']=text; return jsonify(ok=True)
@app.post('/api/heartbeat')
@require_device
def heartbeat():
    devices.touch(session['device_id']); return jsonify(ok=True)
@app.get('/api/device-files')
@require_device
def device_files(): return jsonify(device=session.get('device_id'))
@app.get('/mobile')
@require_device
def mobile(): return render_template('mobile.html')
@app.get('/health')
def health(): return jsonify(status='ok',service='AILASH PHOENIX LINK')
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--http',action='store_true'); p.add_argument('--pin',default=os.environ.get('PHOENIX_PIN','246810')); a=p.parse_args()
    app.config['PIN_HASH']=digest(a.pin)
    cert=Path('certs/localhost.crt'); key=Path('certs/localhost.key')
    sslctx=None if a.http else (str(cert),str(key))
    print(f'AILASH PHOENIX LINK | https://{lan_ip()}:{PORT} | Desktop PIN: {a.pin if os.environ.get("PHOENIX_SHOW_PIN")=="1" else "configured"}')
    app.run(host=HOST,port=PORT,ssl_context=sslctx,threaded=True)
