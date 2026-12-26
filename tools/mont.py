import glob,re,sys;from PIL import Image
F=sorted(glob.glob(__import__('os').environ.get('SD','shots')+'/s*.png'),key=lambda f:int(re.findall(r's(\d+)\.png',f)[0]) if re.findall(r's(\d+)\.png',f) else 0)
F=[f for f in F if re.search(r's\d+\.png$',f)]
if not F:print('화면 없음');sys.exit()
c=1 if len(F)==1 else 2 if len(F)<5 else 3;w,h=(960,720) if c==1 else (640,480) if c==2 else (512,384)
o=Image.new('RGB',(w*c,h*((len(F)+c-1)//c)))
for i,f in enumerate(F):o.paste(Image.open(f).convert('RGB').resize((w,h),1),(i%c*w,i//c*h))
o.save(sys.argv[1])
