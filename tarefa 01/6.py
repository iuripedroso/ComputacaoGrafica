import cv2
import numpy as np

lena = cv2.imread('lena.png')
img_teste = cv2.imread('img_teste.jpg')


for i in range(8):
    bit_mask = 2**i
    plane = np.bitwise_and(lena, bit_mask)
    plane[plane > 0] = 255
    cv2.imwrite(f'6lena_bit_plane_{i}.png', plane)

for i in range(8):
    bit_mask = 2**i
    plane = np.bitwise_and(img_teste, bit_mask)
    plane[plane > 0] = 255
    cv2.imwrite(f'6img_teste_bit_plane_{i}.png', plane)