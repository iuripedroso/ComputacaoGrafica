import cv2
from auxiliares import dft_image, idft_image, gaussian_filter, show_result

imagens = {
    "teste.tif": cv2.imread("teste.tif", 0),
    "img_aluno.jpg": cv2.imread("img_aluno.jpg", 0)
}

for nome, img in imagens.items():
    F = dft_image(img)
    rows, cols = img.shape

    lowpass = gaussian_filter((rows, cols), cutoff=30, highpass=False)
    img_low = idft_image(F * lowpass[:,:,None])

    highpass = gaussian_filter((rows, cols), cutoff=30, highpass=True)
    img_high = idft_image(F * highpass[:,:,None])

    show_result(img, img_low, f"{nome} - Original", "Passa-baixa Gaussiano")
    show_result(img, img_high, f"{nome} - Original", "Passa-alta Gaussiano")
