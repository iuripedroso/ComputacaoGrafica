import cv2
import numpy as np

lena = cv2.imread('lena.png')
img_teste = cv2.imread('img_teste.jpg')

a_lena, b_lena = np.min(lena), np.max(lena)
a_teste, b_teste = np.min(img_teste), np.max(img_teste)

c, d = 0, 100

lena_contrast = ((lena - a_lena) * ((d - c) / (b_lena - a_lena))) + c
img_teste_contrast = ((img_teste - a_teste) * ((d - c) / (b_teste - a_teste))) + c

cv2.imwrite('3lena.png', lena_contrast)
cv2.imwrite('3img_teste.png', img_teste_contrast)