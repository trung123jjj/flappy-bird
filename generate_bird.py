from PIL import Image, ImageDraw

size = 80
img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Bird body (ellipse)
draw.ellipse([10, 20, 60, 55], fill=(255, 165, 0), outline=(200, 120, 0), width=2)

# Wing
draw.ellipse([20, 30, 52, 50], fill=(255, 190, 50))

# Tail
draw.polygon([(12, 28), (2, 18), (2, 42), (12, 40)], fill=(220, 120, 0))

# Eye white
draw.ellipse([38, 24, 52, 38], fill=(255, 255, 255))
# Eye pupil
draw.ellipse([43, 27, 50, 35], fill=(0, 0, 0))
# Highlight
draw.ellipse([45, 28, 48, 31], fill=(255, 255, 255))

# Beak
draw.polygon([(55, 32), (75, 37), (55, 43)], fill=(255, 200, 0))
draw.line([(55, 37), (73, 37)], fill=(200, 160, 0), width=2)

img.save('app/src/main/res/drawable/bird_pixel.png')
print("Bird sprite generated!")
