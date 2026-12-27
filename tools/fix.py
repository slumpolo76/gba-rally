import sys
p=sys.argv[1]; d=bytearray(open(p,'rb').read())
d[0xBD]=(-(sum(d[0xA0:0xBD]))-0x19)&0xFF
d+=bytes(-len(d)%1024); open(p,'wb').write(d)
