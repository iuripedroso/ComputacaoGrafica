import cv2
import numpy as np
from matplotlib import pyplot as plt

imagens = {
    "arara.png": cv2.imread("arara.png", 0),
    "barra1.png": cv2.imread("barra1.png", 0),
    "barra2.png": cv2.imread("barra2.png", 0),
    "barra3.png": cv2.imread("barra3.png", 0),
    "barra4.png": cv2.imread("barra4.png", 0),
    "teste.tif": cv2.imread("teste.tif", 0),
    "img_aluno.jpg": cv2.imread("img_aluno.jpg", 0),
}

spectros = {}
for nome, img in imagens.items():
    if img is None:
        print(f"Erro ao carregar {nome}")
        continue
    F = cv2.dft(np.float32(img), flags=cv2.DFT_COMPLEX_OUTPUT)
    F_shift = np.fft.fftshift(F)
    magnitude_spectrum = 20*np.log(cv2.magnitude(F_shift[:,:,0], F_shift[:,:,1]))
    spectros[nome] = magnitude_spectrum

plt.figure(figsize=(15,10))
for i, (nome, spec) in enumerate(spectros.items()):
    plt.subplot(2, 4, i+1)
    plt.imshow(spec, cmap="gray")
    plt.title(f"Espectro - {nome}")
    plt.axis("off")
plt.show()
