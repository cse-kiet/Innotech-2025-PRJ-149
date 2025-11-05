import os
import cv2
import pytesseract
import numpy as np
from pdf2image import convert_from_path
from PIL import Image
import re
import json
from datetime import datetime
from bs4 import BeautifulSoup
import sys, gc

# ---------------- CONFIG ----------------
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\poppler\bin"

try:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
except pytesseract.TesseractNotFoundError:
    print(f"\n[FATAL ERROR] Tesseract not found at: {TESSERACT_PATH}")
    sys.exit(1)

# ---------------- BLOOD TEST MAPPING ----------------
blood_tests_map = {
    "Hemoglobin": ["hemoglobin", "hgb", "hb", "hemeglobin"],
    "PCV": ["pcv", "packed cell volume", "hematocrit"],
    "RBC Count": ["rbc", "red blood cell count"],
    "MCV": ["mcv"],
    "MCH": ["mch"],
    "MCHC": ["mchc"],
    "RDW": ["rdw"],
    "TLC": ["tlc", "total leukocyte count", "wbc"],
    "Neutrophils": ["neutrophil"],
    "Lymphocytes": ["lymphocyte", "lymph"],
    "Monocytes": ["monocyte"],
    "Eosinophils": ["eosinophil"],
    "Basophils": ["basophil"],
    "Platelet Count": ["platelet"],
    "MPV": ["mpv"],
    "Bilirubin": ["bilirubin"],
    "Creatinine": ["creatinine"],
    "Glucose": ["glucose", "sugar"],
    "Cholesterol": ["cholesterol"],
    "Triglyceride": ["triglyceride"],
    "Uric Acid": ["uric acid"],
    "SGOT/AST": ["sgot", "ast"],
    "SGPT/ALT": ["sgpt", "alt"],
    "Albumin": ["albumin"],
    "Protein": ["protein"],
}

# ---------------- IMAGE PREPROCESSING ----------------
def preprocess_image(img):
    if len(img.shape) == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        gray = img
    _, bin_img = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    return bin_img

# ---------------- OCR FUNCTION ----------------
def image_to_hocr(image):
    config = r'--oem 1 --psm 4 -c tessedit_create_hocr=1'
    return pytesseract.image_to_pdf_or_hocr(image, extension='hocr', config=config).decode('utf-8')

# ---------------- HOCR PARSER ----------------
def clean_numeric_value(text):
    text = text.lower().replace(",", "").strip("|>.,»:")
    m = re.search(r'^[<>]?(\d*\.?\d+)', text)
    return m.group(1) if m else ""

def extract_blood_data_from_hocr(hocr):
    soup = BeautifulSoup(hocr, 'html.parser')
    words = soup.find_all('span', class_='ocrx_word')

    ws = []
    for w in words:
        b = re.search(r'bbox (\d+) (\d+) (\d+) (\d+)', w.get("title", ""))
        if b:
            ws.append({"text": w.text.lower().strip(), "bbox": tuple(map(int, b.groups()))})

    results = {}
    for i, wd in enumerate(ws):
        text = wd['text']
        for name, terms in blood_tests_map.items():
            if any(t in text for t in terms) and name not in results:
                best = None; best_x = 1e9
                for j in range(i+1, min(i+15, len(ws))):
                    nxt = ws[j]
                    if re.match(r'^[<>]?[\d\.,/]+$', nxt['text']):
                        if nxt['bbox'][0] >= wd['bbox'][2] and abs((wd['bbox'][1]+wd['bbox'][3]) - (nxt['bbox'][1]+nxt['bbox'][3])) < 120:
                            if nxt['bbox'][0] - wd['bbox'][2] < best_x:
                                best, best_x = nxt, nxt['bbox'][0]-wd['bbox'][2]
                if best:
                    results[name] = clean_numeric_value(best['text'])
    return results

# ---------------- PROCESS FILE ----------------
def process_file(path):
    if path.lower().endswith(".pdf"):
        pages = convert_from_path(path, dpi=200, poppler_path=POPPLER_PATH, first_page=1, last_page=1)
        img = np.array(pages[0])
        processed = preprocess_image(img)
        hocr = image_to_hocr(processed)
        del img, processed; gc.collect()
    else:
        img = cv2.imread(path)
        processed = preprocess_image(img)
        hocr = image_to_hocr(processed)
        del img, processed; gc.collect()

    return extract_blood_data_from_hocr(hocr)

# ---------------- EXPORT FUNCTION ----------------
def run_ocr(file_path: str):
    return process_file(file_path)
