import cv2
from auxiliares import dft_image, idft_image, band_filters, show_result

imagens = {
    "teste.tif": cv2.imread("teste.tif", 0),
    "img_aluno.jpg": cv2.imread("img_aluno.jpg", 0)
}

for nome, img in imagens.items():
    F = dft_image(img)
    rows, cols = img.shape

    pb = band_filters((rows, cols), D1=20, D2=60, reject=False)
    img_pb = idft_image(F * pb[:,:,None])

    rb = band_filters((rows, cols), D1=20, D2=60, reject=True)
    img_rb = idft_image(F * rb[:,:,None])

    show_result(img, img_pb, f"{nome} - Original", "Passa-banda")
    show_result(img, img_rb, f"{nome} - Original", "Rejeita-banda")
