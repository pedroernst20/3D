import socket,base64,os,json,struct,time,sys
def q(params,wait=6,keys=None):
    s=socket.create_connection(('192.168.1.49',9999),5)
    k=base64.b64encode(os.urandom(16)).decode()
    s.sendall(f'GET / HTTP/1.1\r\nHost: 192.168.1.49:9999\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {k}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode())
    b=b''
    while b'\r\n\r\n' not in b: b+=s.recv(4096)
    b=b.split(b'\r\n\r\n',1)[1]
    d=json.dumps({'method':'get','params':params}).encode(); m=os.urandom(4)
    h=bytes([0x81])+(bytes([0x80|len(d)]) if len(d)<126 else bytes([0x80|126])+struct.pack('>H',len(d)))
    s.sendall(h+m+bytes(c^m[i%4] for i,c in enumerate(d)))
    out={};end=time.time()+wait;s.settimeout(1);acc=b''
    while time.time()<end:
        while len(b)>=2:
            n=b[1]&127;o=2
            if n==126:
                if len(b)<4: break
                n=struct.unpack('>H',b[2:4])[0];o=4
            elif n==127:
                if len(b)<10: break
                n=struct.unpack('>Q',b[2:10])[0];o=10
            if len(b)<o+n: break
            fin=b[0]&128;op=b[0]&15;acc+=b[o:o+n] if op in(0,1) else b'';b=b[o+n:]
            if fin and acc:
                try: out.update(json.loads(acc))
                except Exception: pass
                acc=b''
        if keys and all(x in out for x in keys): break
        try:
            r=s.recv(65536)
            if not r: break
            b+=r
        except socket.timeout: pass
    s.close();return out
if __name__=='__main__':
    o=q({'ReqPrinterPara':1},5)
    print({k:o.get(k) for k in('state','deviceState','printProgress','printFileName','printJobTime','printLeftTime','layer','TotalLayer','nozzleTemp','targetNozzleTemp','bedTemp0','err','materialDetect','materialStatus','usedMaterialLength','realTimeFlow','curFeedratePct','curFlowratePct','zOffset','curPosition')})
    print(sorted(o)[:120])
    h=q({'reqHistory':1},8,['historyList'])
    for e in h.get('historyList',[])[:6]: print({k:v for k,v in e.items() if k!='thumbnail'})
    g=q({'reqGcodeFile':1},8,['retGcodeFileInfo'])
    g=g.get('retGcodeFileInfo',g)
    for part in str(g.get('fileInfo',g) if isinstance(g,dict) else g).split(';'):
        if '_v4_' in part: print(part[:200])
