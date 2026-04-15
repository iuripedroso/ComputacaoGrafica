import cv2
import numpy as np

unequalized_img = cv2.imread('unequalized.jpg', cv2.IMREAD_GRAYSCALE)
img_teste_color = cv2.imread('img_teste.jpg')

unequalized_hist = cv2.calcHist([unequalized_img], [0], None, [256], [0, 256]).flatten() 
np.save('unequalized_histogram.npy', unequalized_hist)

r_hist = cv2.calcHist([img_teste_color[:, :, 2]], [0], None, [256], [0, 256]).flatten() 
g_hist = cv2.calcHist([img_teste_color[:, :, 1]], [0], None, [256], [0, 256]).flatten() 
b_hist = cv2.calcHist([img_teste_color[:, :, 0]], [0], None, [256], [0, 256]).flatten() 
np.save('img_teste_r_hist.npy', r_hist)
np.save('img_teste_g_hist.npy', g_hist)
np.save('img_teste_b_hist.npy', b_hist)

img_teste_gray = cv2.cvtColor(img_teste_color, cv2.COLOR_BGR2GRAY)
img_teste_hist = cv2.calcHist([img_teste_gray], [0], None, [256], [0, 256]).flatten() 
img_teste_norm_hist = img_teste_hist / np.sum(img_teste_hist)
img_teste_acc_hist = np.cumsum(img_teste_hist)
img_teste_norm_acc_hist = img_teste_acc_hist / img_teste_acc_hist[-1] 
np.save('7img_teste_gray_hist.npy', img_teste_hist)
np.save('7img_teste_gray_norm_hist.npy', img_teste_norm_hist)
np.save('7img_teste_gray_acc_hist.npy', img_teste_acc_hist)
np.save('7img_teste_gray_norm_acc_hist.npy', img_teste_norm_acc_hist)