from backend.file_manager import save_chunk,finish_upload
from backend.devices import add_transfer
import uuid
from config import CHUNK_SIZE

def accept_chunk(device_id,upload_id,index,total,filename,rel,data):
    if len(data)>CHUNK_SIZE: raise ValueError('Chunk exceeds 4 MiB limit')
    save_chunk(upload_id,index,total,filename,data)
    add_transfer(upload_id,device_id,filename,total,index+1,'uploading')
    if index+1==total:
        path=finish_upload(upload_id,total,filename,rel)
        add_transfer(upload_id,device_id,filename,total,total,'complete')
        return {'complete':True,'name':path.name}
    return {'complete':False,'received':index+1,'total':total}
