import cv2 as cv
from PIL import Image
# import matplotlib.pyplot as plt
path = 'dataset/img12.jpg'

def show_path(path):
    img = cv.imread(path)
    cv.imshow("img", img)
    cv.waitKey(5000)

def show(img):
    cv.imshow("img", img)
    cv.waitKey(5000)

# show(path)

## Inverted Image
def invert_image(path):
    img = cv.imread(path)
    # img = cv.imread(path, cv.IMREAD_GRAYSCALE)
    inv_img = cv.bitwise_not(img)
    show(inv_img)

# invert_image(path)

## Grayscale
def grayscale(path, i):
    g_img = cv.imread(path, cv.IMREAD_GRAYSCALE) #better
    thresh, im_bw = cv.threshold(g_img, i, 255, cv.THRESH_BINARY) # important for ocr
    show(im_bw)

# for i in range(150, 255, 50):
    # grayscale(path,i)
    # grayscale(path, 200)