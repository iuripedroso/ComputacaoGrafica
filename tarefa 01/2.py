import cv2
img = cv2.imread('img_teste.jpg')
img_negativo = 255 - img
cv2.imshow('negativo', img_negativo)
cv2.waitKey(0)
cv2.destroyAllWindows()
cv2.imwrite('2img_teste.png', img_negativo)
