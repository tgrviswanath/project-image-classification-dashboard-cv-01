"""
Generate sample images for cv-01 Image Classification Dashboard.
Run: pip install Pillow && python generate_samples.py
Output: samples/ folder with 6 images across different categories.
"""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.dirname(__file__)


def solid(path, color, size=(224, 224)):
    img = Image.new("RGB", size, color)
    d = ImageDraw.Draw(img)
    return img, d


def save(img, name):
    img.save(os.path.join(OUT, name))
    print(f"  created: {name}")


def cat():
    img, d = solid("", (210, 180, 140))
    # body
    d.ellipse([60, 100, 164, 190], fill=(180, 140, 100))
    # head
    d.ellipse([72, 50, 152, 120], fill=(180, 140, 100))
    # ears
    d.polygon([(80, 60), (70, 30), (100, 55)], fill=(180, 140, 100))
    d.polygon([(144, 60), (154, 30), (124, 55)], fill=(180, 140, 100))
    # eyes
    d.ellipse([88, 70, 102, 84], fill=(50, 200, 50))
    d.ellipse([122, 70, 136, 84], fill=(50, 200, 50))
    # nose
    d.polygon([(108, 92), (116, 92), (112, 98)], fill=(220, 100, 100))
    d.text((60, 200), "cat", fill=(80, 50, 20))
    return img


def dog():
    img, d = solid("", (200, 160, 110))
    # body
    d.ellipse([50, 110, 174, 200], fill=(160, 120, 80))
    # head
    d.ellipse([68, 45, 156, 125], fill=(160, 120, 80))
    # ears (floppy)
    d.ellipse([55, 55, 85, 110], fill=(130, 90, 50))
    d.ellipse([139, 55, 169, 110], fill=(130, 90, 50))
    # eyes
    d.ellipse([86, 68, 100, 82], fill=(40, 30, 20))
    d.ellipse([124, 68, 138, 82], fill=(40, 30, 20))
    # snout
    d.ellipse([96, 88, 128, 112], fill=(180, 140, 100))
    d.ellipse([106, 94, 118, 104], fill=(40, 30, 20))
    d.text((60, 200), "dog", fill=(80, 50, 20))
    return img


def car():
    img, d = solid("", (200, 220, 240))
    # body
    d.rectangle([30, 120, 194, 180], fill=(220, 50, 50))
    # roof
    d.polygon([(70, 120), (90, 75), (154, 75), (174, 120)], fill=(180, 30, 30))
    # windows
    d.rectangle([95, 80, 148, 118], fill=(180, 220, 255))
    # wheels
    d.ellipse([45, 165, 85, 200], fill=(30, 30, 30))
    d.ellipse([139, 165, 179, 200], fill=(30, 30, 30))
    d.ellipse([55, 172, 75, 193], fill=(150, 150, 150))
    d.ellipse([149, 172, 169, 193], fill=(150, 150, 150))
    d.text((75, 205), "car", fill=(30, 30, 80))
    return img


def airplane():
    img, d = solid("", (135, 180, 220))
    # fuselage
    d.ellipse([30, 95, 194, 135], fill=(240, 240, 240))
    # wings
    d.polygon([(80, 115), (144, 115), (160, 160), (64, 160)], fill=(200, 200, 200))
    # tail
    d.polygon([(160, 100), (194, 70), (194, 115)], fill=(200, 200, 200))
    # windows
    for x in range(70, 160, 20):
        d.ellipse([x, 100, x + 12, 112], fill=(135, 200, 240))
    d.text((60, 200), "airplane", fill=(20, 40, 80))
    return img


def ship():
    img, d = solid("", (100, 160, 210))
    # water
    d.rectangle([0, 160, 224, 224], fill=(30, 100, 180))
    # hull
    d.polygon([(20, 160), (204, 160), (184, 200), (40, 200)], fill=(180, 60, 40))
    # deck
    d.rectangle([50, 120, 174, 162], fill=(220, 200, 160))
    # cabin
    d.rectangle([80, 80, 144, 122], fill=(240, 230, 200))
    # chimney
    d.rectangle([100, 50, 120, 82], fill=(60, 60, 60))
    d.text((70, 205), "ship", fill=(240, 240, 240))
    return img


def bird():
    img, d = solid("", (180, 220, 180))
    # body
    d.ellipse([70, 90, 160, 160], fill=(255, 165, 0))
    # head
    d.ellipse([130, 65, 175, 105], fill=(255, 165, 0))
    # wing
    d.polygon([(75, 110), (30, 80), (70, 150)], fill=(200, 130, 0))
    # beak
    d.polygon([(172, 82), (195, 88), (172, 94)], fill=(255, 220, 0))
    # eye
    d.ellipse([148, 72, 160, 84], fill=(20, 20, 20))
    # branch
    d.rectangle([0, 170, 224, 180], fill=(100, 70, 40))
    d.text((70, 190), "bird", fill=(40, 80, 40))
    return img


if __name__ == "__main__":
    print("Generating cv-01 samples...")
    save(cat(), "sample_cat.jpg")
    save(dog(), "sample_dog.jpg")
    save(car(), "sample_car.jpg")
    save(airplane(), "sample_airplane.jpg")
    save(ship(), "sample_ship.jpg")
    save(bird(), "sample_bird.jpg")
    print("Done — 6 images in samples/")
