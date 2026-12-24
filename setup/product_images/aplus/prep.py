from PIL import Image
import os
R='C:/Users/HP/OneDrive/Desktop/ZIK/lumiryaa/'; M="C:/Users/HP/Downloads/Lumiryaa_By_Product/Lumiryaa_By_Product/"
G='C:/Users/HP/AppData/Local/Temp/claude/s/046638664533/scratchpad/aplus/gen/'
for f in ('ref_face.png','ref_banner.png'): Image.open(G+f).save(f)
i=Image.open(R+'setup/product_images/src/jar_front.png').convert('RGBA'); b=Image.new('RGBA',i.size,(196,184,172,255)); b.alpha_composite(i); b.convert('RGB').save('ref_night.png'); print('jar',i.size)
for k,p in dict(cleanser='02_Velvet_Melt_Cleanser',serum='01_Velvet_Radiance_Serum',spf='03_Radiance_Veil_Moisturiser_SPF50').items(): Image.open(M+p+'/01_Packshot_Front.png').convert('RGB').resize((1400,1400),Image.LANCZOS).save(f'ref_{k}.png')
A=R+'setup/nightcream_film/assets/'
for k in ('cleanser','serum','spf'): print(k,Image.open(A+k+'_ink.png').size)
