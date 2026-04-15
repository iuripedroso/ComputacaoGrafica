import cv2
import numpy as np

lena = cv2.imread('lena.png')
unequalized = cv2.imread('unequalized.jpg')
img_aluno = cv2.imread('img_aluno.jpg')

cdf_lena = np.cumsum(cv2.calcHist([lena], [0], None, [256], [0, 256]).flatten())
cdf_min_lena = np.min(cdf_lena[np.nonzero(cdf_lena)])
equalized_values_lena = np.round((cdf_lena - cdf_min_lena) / (lena.size - cdf_min_lena) * 255)
lena_equalized = equalized_values_lena[lena].astype(np.uint8) 

cdf_unequalized = np.cumsum(cv2.calcHist([unequalized], [0], None, [256], [0, 256]).flatten())
cdf_min_unequalized = np.min(cdf_unequalized[np.nonzero(cdf_unequalized)])
equalized_values_unequalized = np.round((cdf_unequalized - cdf_min_unequalized) / (unequalized.size - cdf_min_unequalized) * 255)
unequalized_equalized = equalized_values_unequalized[unequalized].astype(np.uint8) 

cdf_aluno = np.cumsum(cv2.calcHist([img_aluno], [0], None, [256], [0, 256]).flatten())
cdf_min_aluno = np.min(cdf_aluno[np.nonzero(cdf_aluno)])
equalized_values_aluno = np.round((cdf_aluno - cdf_min_aluno) / (img_aluno.size - cdf_min_aluno) * 255)
img_aluno_equalized = equalized_values_aluno[img_aluno].astype(np.uint8) 

cv2.imwrite('8lena_equalized.png', lena_equalized)
cv2.imwrite('8unequalized_equalized.png', unequalized_equalized)
cv2.imwrite('8img_aluno_equalized.png', img_aluno_equalized)