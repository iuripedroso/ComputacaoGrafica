import cv2
import numpy as np

lena = cv2.imread('lena.png')
img_teste = cv2.imread('img_teste.jpg')


lena_float = lena.astype(np.float32)
teste_float = img_teste.astype(np.float32)

c, g = 0.5, 0.8

lena_normalizado = lena_float / 255
teste_normalizado = teste_float / 255

lena_pot = c * (lena_normalizado ** g)
teste_pot = c * (teste_normalizado ** g)

lena_pot = np.uint8(np.clip(lena_pot * 255, 0, 255))
teste_pot = np.uint8(np.clip(teste_pot * 255, 0, 255))


cv2.imwrite('5lena.png', lena_pot)
cv2.imwrite('5img_teste.png', teste_pot)
