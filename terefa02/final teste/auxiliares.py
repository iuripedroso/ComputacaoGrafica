import cv2
import numpy as np
from matplotlib import pyplot as plt

def show_result(img, filtered, title1="Original", title2="Filtrada"):
    plt.figure(figsize=(10,5))
    plt.subplot(121), plt.imshow(img, cmap="gray"), plt.title(title1), plt.axis("off")
    plt.subplot(122), plt.imshow(filtered, cmap="gray"), plt.title(title2), plt.axis("off")
    plt.show()

def dft_image(img):
    F = cv2.dft(np.float32(img), flags=cv2.DFT_COMPLEX_OUTPUT)
    return np.fft.fftshift(F)

def idft_image(F_shift):
    F_ishift = np.fft.ifftshift(F_shift)
    img_back = cv2.idft(F_ishift)
    return cv2.magnitude(img_back[:,:,0], img_back[:,:,1])

def gaussian_filter(shape, cutoff, highpass=False):
    rows, cols = shape
    crow, ccol = rows//2, cols//2
    mask = np.zeros((rows, cols), np.float32)
    for u in range(rows):
        for v in range(cols):
            D = ((u-crow)**2 + (v-ccol)**2)**0.5
            mask[u,v] = np.exp(-(D**2) / (2*(cutoff**2)))
    if highpass:
        mask = 1 - mask
    return mask

def band_filters(shape, D1, D2, reject=False):
    rows, cols = shape
    crow, ccol = rows//2, cols//2
    mask = np.zeros((rows, cols), np.float32)
    for u in range(rows):
        for v in range(cols):
            D = ((u-crow)**2 + (v-ccol)**2)**0.5
            if D1 < D < D2:
                mask[u,v] = 0 if reject else 1
            else:
                mask[u,v] = 1 if reject else 0
    return mask
