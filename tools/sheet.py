"""모은 화면을 한 장에 12개씩: python tools/sheet.py 이름 → shots/sh_이름_k.png"""
import sys,glob;from PIL import Image
for nm in sys.argv[1:]:
    F=sorted(glob.glob('shots/mk/%s_[0-9]*.png'%nm))
    for k in range(0,len(F),12):
        o=Image.new('RGB',(1536,1536))
        for i,f in enumerate(F[k:k+12]):o.paste(Image.open(f).resize((512,384),1),(i%3*512,i//3*384))
        o.save('shots/sh_%s_%d.png'%(nm,k//12))
    print(nm,len(F),(len(F)+11)//12)
