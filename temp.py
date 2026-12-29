from base64 import b64decode

def decrypt_token(tkn: str) -> str:
    p1 = tkn[:len(tkn)//2][::-1]
    p2 = tkn[len(tkn)//2:][::-1]
    p1 = b64decode(p1.encode('utf-8'))
    p1 = p1.decode('utf-8')
    p2 = b64decode(p2.encode('utf-8'))
    p2 = p2.decode('utf-8')
    return p2+p1

from json import dumps 
print(dumps((open('tokens.json','r').readlines()), indent=2, ensure_ascii=False))

if __name__ == '__main__': print(decrypt_token('==QO0ADM3kTZmRTNiRDNjFDM==QOxkDMzQjZ4ADZ4YzNhZTN'))