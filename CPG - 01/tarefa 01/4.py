import cv2
import numpy as np

lena = cv2.imread('lena.png')
img_aluno = cv2.imread('img_aluno.jpg')


lena_float = lena.astype(np.float32)
aluno_float = img_aluno.astype(np.float32)


R_lena = np.max(lena_float)
C_lena = 255 / np.log(1 + R_lena)
lena_log = C_lena * np.log(1 + lena_float)

R_aluno = np.max(aluno_float)
C_aluno = 255 / np.log(1 + R_aluno)
aluno_log = C_aluno * np.log(1 + aluno_float)


lena_log = np.uint8(np.clip(lena_log, 0, 255))
aluno_log = np.uint8(np.clip(aluno_log, 0, 255))


cv2.imwrite('4lena.png', lena_log)
cv2.imwrite('4img_aluno.png', aluno_log)
