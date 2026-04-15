import cv2
import numpy as np

def cinza (img):
    c = img[:,:,0]//3 + img[:,:,1]//3 + img[:,:,2]//3
    # c = c.astype('uint8')

    return c

def cinza02 (img):
    c = img[:,:,0]/3 + img[:,:,1]/3 + img[:,:,2]/3
    c = c.astype('uint8')

    return c

def cinza03 (img):
    c = 255 - img
    return c

def redimensiona (img):
    nova_largura = 900
    nova_altura = 710
    novo_tamanho = (nova_largura, nova_altura)

    imagem_redimensionada = cv2.resize(img, novo_tamanho)
    
    return imagem_redimensionada

def normalizacao(img, c, d):
    a = np.min(img)
    b = np.max(img)

    norm = (img - a) * ((d - c) / (b - a)) + c
    print(norm.dtype)
    norm = norm.astype(np.uint8)
    
    print(norm.dtype)
    
    return norm


img = cv2.imread('laurakabresku.jpg')
img = cinza02(img)

#img = normalizacao(img, 0, 100)

img = redimensiona(img)

cv2.imshow('teste', img)
cv2.waitKey(0)
cv2.destroyAllWindows()

cv2.imwrite('saida.jpg', img)

