from pathlib import Path
from werkzeug.utils import secure_filename
from config import STORAGE_DIR, MAX_UPLOAD
import os, shutil, zipfile

def safe_path(rel=''):
    root=STORAGE_DIR.resolve(); p=(root/rel).resolve()
    if p != root and root not in p.parents: raise ValueError('Path outside shared storage')
    return p

def listing(rel=''):
    p=safe_path(rel)
    if not p.exists() or not p.is_dir(): raise ValueError('Folder not found')
    rows=[]
    for x in p.iterdir():
        try:
            st=x.stat(); rows.append({'name':x.name,'path':str(x.relative_to(STORAGE_DIR)),'dir':x.is_dir(),'size':st.st_size,'modified':st.st_mtime})
        except OSError: pass
    return sorted(rows,key=lambda x:(not x['dir'],x['name'].lower()))

def create_folder(rel,name):
    n=secure_filename(name)
    if not n: raise ValueError('Invalid folder name')
    p=safe_path(rel)/n; p.mkdir(exist_ok=False); return n

def delete(rel):
    p=safe_path(rel)
    if p==STORAGE_DIR.resolve(): raise ValueError('Cannot delete storage root')
    if p.is_dir(): shutil.rmtree(p)
    elif p.exists(): p.unlink()

def rename(rel,new_name):
    p=safe_path(rel); n=secure_filename(new_name)
    if not n: raise ValueError('Invalid name')
    target=p.with_name(n)
    if target.exists(): raise ValueError('Destination already exists')
    p.rename(target); return str(target.relative_to(STORAGE_DIR))

def chunk_path(upload_id):
    if not upload_id.isalnum(): raise ValueError('Invalid transfer ID')
    d=(STORAGE_DIR/'.chunks'); d.mkdir(exist_ok=True); return d/upload_id

def save_chunk(upload_id,index,total,filename,data):
    if total<1 or total>MAX_UPLOAD: raise ValueError('Invalid upload size')
    if index<0 or index>=total: raise ValueError('Invalid chunk index')
    base=chunk_path(upload_id); base.mkdir(exist_ok=True)
    part=base/f'{index:08d}.part'
    with open(part,'wb') as f: f.write(data)
    return part

def finish_upload(upload_id,total,filename,rel=''):
    base=chunk_path(upload_id); name=secure_filename(filename) or 'upload.bin'; dest=safe_path(rel)/name
    if dest.exists(): dest=safe_path(rel)/(dest.stem+'_'+upload_id[:6]+dest.suffix)
    with open(dest,'wb') as out:
        for i in range(total):
            part=base/f'{i:08d}.part'
            if not part.exists(): raise ValueError(f'Missing chunk {i}')
            with open(part,'rb') as src: shutil.copyfileobj(src,out)
    shutil.rmtree(base,ignore_errors=True); return dest
