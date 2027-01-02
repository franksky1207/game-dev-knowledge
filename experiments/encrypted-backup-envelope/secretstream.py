import ctypes as C
import json, sys
from pathlib import Path
s=C.CDLL("libsodium.so.23")
assert s.sodium_init()>=0
s.sodium_version_string.restype=C.c_char_p
prefix="crypto_secretstream_xchacha20poly1305_"
def getter(name):
    f=getattr(s,prefix+name);f.restype=C.c_size_t if name.endswith("bytes") else C.c_ubyte
    return f()
statebytes,abytes,headerbytes,keybytes=(getter(n) for n in ("statebytes","abytes","headerbytes","keybytes"))
msg_tag,final_tag=getter("tag_message"),getter("tag_final")
P=C.c_void_p; L=C.c_ulonglong; U=C.c_ubyte
def bind(name,args,ret=C.c_int):
    f=getattr(s,prefix+name);f.argtypes=args;f.restype=ret;return f
keygen=bind("keygen",[P],None)
init_push=bind("init_push",[P,P,P])
push=bind("push",[P,P,C.POINTER(L),P,L,P,L,U])
init_pull=bind("init_pull",[P,P,P])
pull=bind("pull",[P,P,C.POINTER(L),C.POINTER(U),P,L,P,L])
def buffer(n):return C.create_string_buffer(n)
def message(m):return C.create_string_buffer(m)
key=buffer(keybytes);keygen(key)
data=[b"part A",b"part B",b"part C"]
enc=buffer(statebytes);header=buffer(headerbytes)
assert init_push(enc,header,key)==0
chunks=[]
for i,m in enumerate(data):
    c=buffer(len(m)+abytes);cl=L()
    assert push(enc,c,C.byref(cl),message(m),len(m),None,0,final_tag if i==len(data)-1 else msg_tag)==0
    chunks.append(c.raw[:cl.value])
def receive(frames):
    dec=buffer(statebytes);assert init_pull(dec,header,key)==0
    valid_chunks=0;completed=False;plain=[]
    for i,m in enumerate(frames):
        if completed:return {"accepted":False,"valid_frames":valid_chunks,"why":"extra after final"}
        o=buffer(max(1,len(m)));ol=L();tag=U()
        if pull(dec,o,C.byref(ol),C.byref(tag),message(m),len(m),None,0)!=0:
            return {"accepted":False,"valid_frames":valid_chunks,"why":"frame auth"}
        valid_chunks+=1;plain.append(o.raw[:ol.value])
        if tag.value==final_tag:completed=True
    if not completed:return {"accepted":False,"valid_frames":valid_chunks,"why":"missing final"}
    return {"accepted":plain==data,"valid_frames":valid_chunks,"why":"complete"}
cases={"valid":receive(chunks),"truncated_last":receive(chunks[:-1]),
       "removed_middle":receive([chunks[0],chunks[2]]),"reordered":receive([chunks[1],chunks[0],chunks[2]]),
       "duplicated":receive([chunks[0],chunks[0],chunks[1],chunks[2]]),
       "extra_after_final":receive(chunks+[chunks[2]])}
assert cases["valid"]["accepted"] and all(not v["accepted"] for k,v in cases.items() if k!="valid")
assert cases["truncated_last"]["valid_frames"]==2 and cases["truncated_last"]["why"]=="missing final"
s.sodium_memzero.argtypes=[P,C.c_size_t];s.sodium_memzero(key,keybytes)
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("secretstream-results.json")
result={"libsodium":s.sodium_version_string().decode(),"cases":cases}
out.write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
