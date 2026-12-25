from PIL import Image
W=Image.new("RGB",(1300,1580),(70,90,80))
for k,n in enumerate(["tarde","noite"]):W.paste(Image.open(n+".png").resize((640,480),0),(k*650,0))
x=0
for n,w,h,f in [("javali",96,72,0),("armadura",80,96,2),("dragao",200,176,0)]:
    i=Image.open(n+".png").crop((w*f,0,w*f+w,h)).resize((w*3,h*3),0);W.paste(i,(x,490),i);x+=w*3+10
for f in (1,6):
    i=Image.open("coruja.png").crop((240*f,0,240*f+240,120)).resize((480,240),0);W.paste(i,(490*(f>1),1010),i)
x=0
for n in ["livia","livia2","ravi","ravi2","murilo","murilo2"]:
    i=Image.open(n+".png").resize((192,192),0);W.paste(i,(x,1300),i);x+=200
W.save("/tmp/a.png")