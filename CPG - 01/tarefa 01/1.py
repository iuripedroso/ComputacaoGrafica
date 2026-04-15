import cv2
img = cv2.imread('img_teste.jpg', cv2.IMREAD_GRAYSCALE)
cv2.imshow('Niveis de Cinza', img)
cv2.waitKey(0)
cv2.destroyAllWindows()
cv2.imwrite('1.2img_teste.png', img)
