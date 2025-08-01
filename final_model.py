import pytesseract
from pytesseract import Output
from PIL import Image
from scipy.ndimage import rotate
import numpy as np
import re
import cv2

def preprocess_image(path):
    try:
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        img = cv2.resize(img, None, fx=1.4, fy=1.4, interpolation=cv2.INTER_CUBIC)
        angle, img = correct_skew(img)

        _, thresh = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY+cv2.THRESH_OTSU)
        processed_img = cv2.medianBlur(thresh, 3)

        return processed_img
    except Exception as e:
        print(f'Error: {e}')
        return None
    
def preprocess_image2(path):
    g_img = cv2.imread(path, cv2.IMREAD_GRAYSCALE) 
    im_bw = cv2.adaptiveThreshold(g_img, 255,
                                  cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                  cv2.THRESH_BINARY, 11, 2)
    return im_bw
    
def text_extract_pytesseract(img):
    if img is None:
        print("There is", Exception)
        return None
    # img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
    # img = Image.open(img_path)
    # img = img.convert('L')
    data = pytesseract.image_to_data(img, output_type=Output.DICT)
    word = []
    for i in range(len(data['text'])):
        if data['conf'][i]>0:
            word.append(data['text'][i])
            # conf.append(data['conf'][i])
            # print(data['text'][i], "--", data['conf'][i])
            # print(data['text'][i])

    return word

def extractor(word: list):
    name = "Nan"
    dob = "Nan"
    cnt=0
    aadhaar_number = "Nan"

    if word is None:
         
        return None
    for text in word:
        if re.fullmatch(r"\d{2}\/\d{2}\/\d{4}", text):
            dob = text
        if aadhaar_number=="Nan" and re.fullmatch(r"\d{4}", text):
            cnt+=1
            if cnt==3:
                i = word.index(text)
                aadhaar_number = word[i-2]+' '+word[i-1]+' '+word[i]
        else:
            cnt=0
        if re.search(r"[d][o0][b8][::]", text.lower()):
            idx = word.index(text)
            while(idx>0):
                if re.fullmatch(r"[a-zA-Z]+", word[idx-1]) and re.fullmatch(r"[a-zA-Z]+", word[idx]):
                    name = word[idx-1]+' '+word[idx]
                    break
                else:
                    idx-=1

    print(name)
    print(dob)
    print(aadhaar_number)
    data = {
        "Name": name,
        "DOB": dob,
        "Aadhar Number": aadhaar_number
    }

    return data

def correct_skew(gray, delta=1, limit=5):
    def determine_score(arr, angle):
        data = rotate(arr, angle, reshape=False, order=0)
        histogram = np.sum(data, axis=1, dtype=float)
        score = np.sum((histogram[1:] - histogram[:-1]) ** 2, dtype=float)
        return histogram, score

    # gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1] 

    scores = []
    angles = np.arange(-limit, limit + delta, delta)
    for angle in angles:
        histogram, score = determine_score(thresh, angle)
        scores.append(score)

    best_angle = angles[scores.index(max(scores))]

    (h, w) = gray.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, best_angle, 1.0)
    corrected = cv2.warpAffine(gray, M, (w, h), flags=cv2.INTER_CUBIC, \
            borderMode=cv2.BORDER_REPLICATE)

    return best_angle, corrected

def noise_remove(image):
    image = cv2.medianBlur(image, 3)
    kernel = np.ones((1,1), np.uint8)
    image = cv2.dilate(image, kernel, iterations=8)
    kernel = np.ones((1,1), np.uint8)
    image = cv2.erode(image, kernel, iterations=1)
    image = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel)
    return image

def process_img(path):
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    img = cv2.resize(img, None, fx=1.4, fy=1.4, interpolation=cv2.INTER_CUBIC)
    angle, gray = correct_skew(img)
    gray = cv2.adaptiveThreshold(gray, 255,
                                    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                    cv2.THRESH_BINARY, 
                                    3, 2)
    processed_img = cv2.medianBlur(gray, 3)
    return processed_img

def model(img_path):
    img = process_img(img_path)
    word = text_extract_pytesseract(img)
    return extractor(word)
                
if __name__ == "__main__":

    path = "dataset/img5.jpg"
    path = 'dataset/img41.jpg'
    print(model('dataset/img8.jpg'))
