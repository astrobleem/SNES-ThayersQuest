"""Compile the decision panels into OBJ tiles, independent of the movie and save ID."""
from pathlib import Path
from functools import lru_cache
import struct
import sys

from PIL import Image, ImageDraw

import cp_sprites as art
from q_campaign import ITEMS, campaign

# Two sprite palettes. The five paper/ink pairs in palette 6 let the
# selection bar move without replacing any artwork or modifying the film.
NAVY, BLUE, BRONZE, GOLD, CREAM = 1, 2, 3, 4, 5
BASE = [0, 0x080c20, 0x18274c, 0x945632, 0xf5b643, 0xffefc0]
FIXED = BASE + [0x293b68, 0x573122, 0xffda73, 0xbc823a, 0x68efdf,
                0x1393ac, 0xad263e, 0xff5059, 0xffffff, 0x95c9fa]
W = 192
BOTTOM = 182  # 0-based screen line, before the forced blank on NTSC
FOOT_Y = BOTTOM-16
LEFT = (256-W)//2
FOOT = 0x80

def pal(colors):
    return struct.pack('<16H', *(sum(((rgb >> (19-8*c))&31) << (5*c) for c in range(3))
                                 for rgb in colors))

def selection(i):
    ink = BASE + [0x132044]*5 + [0xfff5d8]*5
    ink[6+i], ink[11+i] = 0xffd477, 0x14132e
    return pal(ink)

# Narrow, hand-pixelled capitals keep labels readable at the native dot pitch.
FONT = {
    'A':'0e11111f111111','B':'1e11111e11111e','C':'0f10101010100f',
    'D':'1e11111111111e','E':'1f10101e10101f','F':'1f10101e101010',
    'G':'0f10101711110f','H':'1111111f111111','I':'0e04040404040e',
    'J':'0702020202120c','K':'11121418141211','L':'1010101010101f',
    'M':'111b1515111111','N':'11191915131311','O':'0e11111111110e',
    'P':'1e11111e101010','Q':'0e11111115120d','R':'1e11111e141211',
    'S':'0f10100e01011e','T':'1f040404040404','U':'1111111111110e',
    'V':'11111111110a04','W':'1111111515150a','X':'11110a040a1111',
    'Y':'11110a04040404','Z':'1f01020408101f',
    '0':'0e11131519110e','1':'040c040404040e','2':'0e11010204081f',
    '3':'1e01010e01011e','4':'02060a121f0202','5':'1f10101e01011e',
    '6':'0e10101e11110e','7':'1f010204080808','8':'0e11110e11110e',
    '9':'0e11110f01010e',"'":'04040400000000',' ':'00000000000000',
    '/':'01010204081010','&':'0c12140815120d','!':'04040404040004',
    '.':'00000000000004','-':'0000001f000000',',':'00000000000408',
    '?':'0e110102040004',':':'00040000000400'
}

def text(d,x,y,s,ink):
    for char in s.upper():
        for j,row in enumerate(bytes.fromhex(FONT[char])):
            for k in range(5):
                if row & (16>>k):
                    d.point((x+k,y+j),ink)
        x+=6

def diamond(d,x,y,light=5,deep=4):
    d.polygon([(x,y-3),(x+3,y),(x,y+3),(x-3,y)],deep)
    d.line((x-2,y,x,y-2,x+1,y-1),light)
    d.point((x,y+1),light)

def new(height):
    im=Image.new('P',(W,height),NAVY)
    return im,ImageDraw.Draw(im)

def edges(d,y,h):
    for x in (0,W-1):
        sign=1 if x==0 else -1
        for i,c in enumerate((NAVY,BRONZE,GOLD,NAVY,BLUE,NAVY)):
            d.line((x+i*sign,y,x+i*sign,y+h-1),c)

def banner(d,name):
    # Double metal frame, inset parchment and a small faceted seal.
    assert len(name)<=21, name
    d.rectangle((0,0,191,15),NAVY)
    d.rectangle((1,1,190,14),3)
    d.rectangle((2,2,189,13),8)
    d.rectangle((3,3,188,12),9)
    d.rectangle((4,3,187,11),8)
    d.line((4,3,187,3),5)
    d.line((4,13,187,13),3)
    for x in (1,190):
        step = 1 if x==1 else -1
        d.polygon([(x,1),(x+step*13,1),(x+step*6,8),(x+step*13,14),(x,14)],7)
        d.line((x,1,x+step*13,1,x+step*7,7,x+step*13,14,x,14),4)
        diamond(d,x+step*4,7,10,11)
    text(d,18,4,name,NAVY)
    d.rounded_rectangle((148,3,178,12),radius=3,fill=7)
    d.rectangle((149,4,177,11),NAVY)
    edges(d,14,2)

def button(d,x,y,key,c=GOLD):
    d.rounded_rectangle((x,y,x+10,y+10),radius=3,fill=NAVY,outline=c)
    text(d,x+3,y+2,key,c)

def foot(kind):
    im,d=new(16)
    d.rectangle((3,0,W-4,12),BLUE)
    edges(d,0,14)
    d.line((2,0,189,0),3)
    d.line((3,1,188,1),6)
    d.line((1,14,190,14),3)
    d.line((2,13,189,13),4)
    for x in (6,185):
        diamond(d,x,11,5,4)
    if kind=='choice':
        button(d,15,2,'A',10)
        text(d,30,4,'SELECT',5)
        button(d,74,2,'B',8)
        text(d,89,4,'REPLAY',5)
        text(d,133,4,'SEL',15)
        text(d,157,4,'HINT',5)
    elif kind=='pack':
        button(d,14,2,'A',10)
        text(d,29,4,'USE',5)
        button(d,56,2,'B',8)
        text(d,71,4,'BACK',5)
        text(d,108,4,'PAGE',15)
    return im

def panel(s,take):
    rows=[]
    for name,_ in s.options:
        key,sep,label=name.partition(' ')
        rows.append((key,label) if sep and key.isnumeric() else ('',name))
    if take:
        rows.append(('Y','TAKE '+ITEMS[s.take[0]]))
    if s.key!='doors':
        rows.append(('X','MAGIC & INVENTORY'))
    n=len(rows)
    assert 1<=n<=5
    height=(0,32,48,64,64,80)[n]
    im,d=new(height)
    banner(d,s.title)
    edges(d,16,height-16)
    centers=[]
    for j,(key,label) in enumerate(rows):
        a=16+(height-16)*j//n
        b=16+(height-16)*(j+1)//n
        y=(a+b)//2
        centers.append(y)
        paper,ink=6+j,11+j
        d.rectangle((6,a,185,b-2),paper)
        d.line((7,b-1,184,b-1),1)
        if key:
            button(d,27,y-5,key,5 if key in 'XY' else 4)
        else:
            diamond(d,32,y)
        assert len(label)<=22, label
        text(d,41,y-3,label,ink)
        if key in ('Y','X'):
            diamond(d,178,y)
    return im,centers

@lru_cache(None)
def encode(data):
    return art.bitplanes([data[i:i+8] for i in range(0,64,8)])

def tile(im,x,y):
    return encode(im.crop((x,y,x+8,y+8)).tobytes())

def large(im):
    # The lower half of a 16x16 OBJ is 16 characters after its upper half.
    # Pack successive blocks eight across, padding only the last partial row.
    width,h=im.size
    cells=[(x,y) for y in range(0,h,16) for x in range(0,width,16)]
    buf=bytearray(((len(cells)+7)//8)*1024)
    for i,(x,y) in enumerate(cells):
        for dx,dy,j in ((0,0,0),(8,0,1),(0,8,16),(8,8,17)):
            pos=(index(i)+j)*32
            buf[pos:pos+32]=tile(im,x+dx,y+dy)
    return buf

def index(i):
    return (i//8)*32 + (i%8)*2

def obj(oam,i,x,y,t,attr=0x3e):
    assert 0<=i<128 and 0<=x<256 and 0<y<225 and t<=255
    struct.pack_into('4B',oam,i*4,x,y,t,attr)

def arrange(height,kind):
    oam=bytearray(art.HIDDEN*128)
    top=FOOT_Y-height
    for y in range(2):
        for x in range(24):
            k=y*24+x
            # Page digits must precede the opaque footer in OAM priority.
            slot=51+k if kind=='pack' and k<3 else k
            obj(oam,slot,LEFT+x*8,FOOT_Y+y*8,FOOT+(48 if kind=='pack' else 0)+k)
    for h in range(3):
        obj(oam,48+h,LEFT+150+h*9,top+4,ord('#'),0x36)
    for i in range(12*height//16):
        row,col=divmod(i,12)
        obj(oam,64+i,LEFT+16*col,top+16*row,index(i),0x3f if row==0 else 0x3d)
    return oam

def sword():
    im=Image.new('P',(16,16))
    d=ImageDraw.Draw(im)
    d.line((1,7,13,7),1,5)
    d.line((5,6,12,6),14)
    d.line((6,7,14,7),15)
    d.line((6,8,12,8),11)
    d.point((15,7),14)
    d.line((0,7,4,7),4)
    d.line((4,3,4,11),3,3)
    d.line((4,3,4,11),8)
    d.line((5,3,6,4),4)
    d.line((5,11,6,10),4)
    diamond(d,4,7,10,11)
    return im


def pack():
    # Reserve 16 large tiles for the heading and the shared side rails.
    # The next four groups of eight large tiles hold the current page.
    oam=arrange(80,'pack')
    headers=[]
    for label in ('Magic & Inventory','No effect here'):
        im,d=new(32)
        banner(d,label)
        edges(d,16,16)
        rails=im.crop((160,16,192,32))
        im.paste(rails,(32,16))
        headers.append(large(im)[:2048])
    for row in range(4):
        for col in range(12):
            cell=12*(row+1)+col
            tile_no = (12+col if col<2 else col+4 if col>=10 else 16+row*8+col-2)
            obj(oam,64+cell,LEFT+col*16,FOOT_Y-64+16*row,index(tile_no),0x3f)
    for i,c in enumerate('1/1'):
        obj(oam,i,LEFT+138+i*9,FOOT_Y+4,ord(c),0x30)
    items=[]
    for label in ('',*ITEMS.values()):
        for active in (False,True):
            im=Image.new('P',(128,16),NAVY)
            d=ImageDraw.Draw(im)
            d.rectangle((0,1,127,14),8 if active else BLUE)
            if label:
                diamond(d,9,8,5 if not active else 10,4 if not active else 11)
                text(d,18,5,label,1 if active else 5)
            items.append(large(im))
    return oam,b''.join(headers),b''.join(items)


def hint_frame():
    im,d=new(32)
    banner(d,'Hint')
    im.paste(foot('hint'),(0,16))
    button(d,LEFT+42,18,'B',8)
    text(d,LEFT+57,20,'Back',5)
    oam=bytearray(art.HIDDEN*128)
    for i in range(24):
        obj(oam,i,LEFT+i*8,FOOT_Y-8,i,0x3f)
        row,col=divmod(i,12)
        obj(oam,64+i,LEFT+16*col,FOOT_Y-24+row*24,index(8+i),0x3f)
    for h in range(3):
        obj(oam,48+h,LEFT+150+h*9,FOOT_Y-20,ord('#'),0x36)
    return oam,large(im)


def hint_text(label):
    im,d=new(8)
    edges(d,0,8)
    assert len(label)<=29
    text(d,(W-6*len(label))//2,0,label,CREAM)
    return b''.join(tile(im,x,0) for x in range(0,W,8))


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    footers=[foot(k) for k in ('choice','pack')]
    static=b''.join(tile(im,x,y) for im in footers for y in (0,8) for x in range(0,W,8))
    (out/'static.bin').write_bytes(static+large(sword()))
    (out/'colors.bin').write_bytes(selection(0)+pal(FIXED))
    (out/'bars.bin').write_bytes(b''.join(selection(i) for i in range(5)))
    sections=[]
    blobs={}
    def emit(label,data):
        data=bytes(data)
        if data in blobs:
            return blobs[data]
        blobs[data]=label
        (out/(label+'.bin')).write_bytes(data)
        sections.extend([f'.section "{label}" superfree',label+':',
                         f'  .incbin "build/menu/{label}.bin"', '.ends'])
        return label

    pack_oam,heads,items=pack()
    hint_oam,frame=hint_frame()
    emit('qMenuHeads',heads)
    emit('qMenuItems',items)
    emit('qHintFrame',frame)
    emit('qEmptyTip',hint_text('Your pack is empty'))
    emit('qUndoTip',hint_text('Start then X to undo Release'))
    layouts=[pack_oam,hint_oam]
    records=[]
    hints=[]
    for i,s in enumerate(campaign().values()):
        if not (s.options or s.take or s.use):
            records.append('  .dsb 32,0')
            hints.append('  .dsb 4,0')
            continue
        hint=emit(f'qTip{i}',hint_text(s.hint or 'Try another path or item'))
        hints.append(f'  .dw {hint}\n  .db :{hint},0')
        for take in (False, True):
            im,centers=panel(s,take and s.take)
            h=im.height
            oam=arrange(h,'choice')
            if s.key=='doors':
                # This is the only timed prompt. The timer replaces the
                # ordinary replay and hint shortcuts, which are disabled here.
                extra=foot('trial')
                d=ImageDraw.Draw(extra)
                button(d,26,2,'A',10)
                text(d,41,4,'Choose',5)
                text(d,107,4,'Time',15)
                full,_=new(h+16)
                full.paste(im,(0,0))
                full.paste(extra,(0,h))
                im=full
                oam[:48*4]=art.HIDDEN*48
                for col in range(12):
                    k=12*(h//16)+col
                    obj(oam,64+k,LEFT+16*col,FOOT_Y,index(k),0x3f)
                obj(oam,51,LEFT+140,FOOT_Y+4,ord('8'),0x30)
            if oam not in layouts:
                layouts.append(oam)
            data=large(im)
            if im.height%32:
                del data[-256:]
            assert len(data)<=7936
            name=emit(f'qPanel{i}_{int(take)}',data)
            pos=[FOOT_Y-h+c-7 for c in centers]+[0]*(8-len(centers))
            records.extend([f'  .dw {name}', f'  .db :{name},0',
                            f'  .dw {len(data)},{512*layouts.index(oam)}',
                            '  .db '+','.join(map(str,pos))])
    # One 32-byte record per campaign room, split into ordinary and pickup
    # variants. Non-interactive chapters occupy their indices but have no art.
    sections.extend(['.section "TQ menu index" superfree','qMenuRecords:',*records,
                     'qMenuHints:',*hints,'qMenuLayouts:',
                     '  .incbin "build/menu/layouts.bin"','qMenuBars:',
                     '  .incbin "build/menu/bars.bin"','.ends'])
    (out/'layouts.bin').write_bytes(b''.join(layouts))
    (out/'data.inc').write_text('\n'.join(sections)+'\n')


if __name__=='__main__':
    build(Path(sys.argv[1]))
