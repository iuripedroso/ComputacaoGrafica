import cv2
import numpy as np
import matplotlib.pyplot as plt
from auxiliares import dft_image, idft_image, gaussian_filter, band_filters


def processar_exercicio1(imagens, axes, idx):
    for nome, img in imagens.items():
        if img is None:
            continue
        F = dft_image(img)
        mag = 20*np.log(cv2.magnitude(F[:,:,0], F[:,:,1]) + 1)
        axes[idx].imshow(mag, cmap="gray")
        axes[idx].set_title(f"Espectro - {nome}", fontsize=8)
        axes[idx].axis("off")
        idx += 1
    return idx


def processar_exercicio2(imagens, axes, idx):
    for nome, img in imagens.items():
        if img is None:
            continue
        F = dft_image(img)
        rows, cols = img.shape

        low = gaussian_filter((rows, cols), 30, highpass=False)
        img_low = idft_image(F * low[:,:,None])

        high = gaussian_filter((rows, cols), 30, highpass=True)
        img_high = idft_image(F * high[:,:,None])

        axes[idx].imshow(img_low, cmap="gray")
        axes[idx].set_title(f"{nome} - Passa-baixa", fontsize=8)
        axes[idx].axis("off")
        idx += 1

        axes[idx].imshow(img_high, cmap="gray")
        axes[idx].set_title(f"{nome} - Passa-alta", fontsize=8)
        axes[idx].axis("off")
        idx += 1

    return idx

def processar_exercicio3(axes, idx):
    arara = cv2.imread("arara.png", 0)
    mask = cv2.imread("arara_filtro.png", 0)
    if arara is None or mask is None:
        return idx

    mask = cv2.resize(mask, (arara.shape[1], arara.shape[0])) / 255.0
    F_arara = dft_image(arara)
    arara_filtered = idft_image(F_arara * mask[:,:,None])

    axes[idx].imshow(arara, cmap="gray")
    axes[idx].set_title("Arara Original", fontsize=8)
    axes[idx].axis("off")
    idx += 1

    axes[idx].imshow(arara_filtered, cmap="gray")
    axes[idx].set_title("Arara Filtrada", fontsize=8)
    axes[idx].axis("off")
    idx += 1

    return idx

def processar_exercicio4(imagens, axes, idx):
    for nome, img in imagens.items():
        if img is None:
            continue
        F = dft_image(img)
        rows, cols = img.shape

        pb = band_filters((rows, cols), 20, 60, reject=False)
        img_pb = idft_image(F * pb[:,:,None])

        rb = band_filters((rows, cols), 20, 60, reject=True)
        img_rb = idft_image(F * rb[:,:,None])

        axes[idx].imshow(img_pb, cmap="gray")
        axes[idx].set_title(f"{nome} - Passa-banda", fontsize=8)
        axes[idx].axis("off")
        idx += 1

        axes[idx].imshow(img_rb, cmap="gray")
        axes[idx].set_title(f"{nome} - Rejeita-banda", fontsize=8)
        axes[idx].axis("off")
        idx += 1

    return idx

if __name__ == "__main__":
    imagens = {
        "arara.png": cv2.imread("arara.png", 0),
        "barra1.png": cv2.imread("barra1.png", 0),
        "barra2.png": cv2.imread("barra2.png", 0),
        "barra3.png": cv2.imread("barra3.png", 0),
        "barra4.png": cv2.imread("barra4.png", 0),
        "teste.tif": cv2.imread("teste.tif", 0),
        "img_aluno.jpg": cv2.imread("img_aluno.jpg", 0),
    }

    num_subplots = (
        len(imagens) +      # exercício 1
        2*2 +               # exercício 2 (duas imagens, dois filtros)
        2 +                 # exercício 3
        2*2                 # exercício 4 (duas imagens, dois filtros)
    )

    cols = 4
    rows = int(np.ceil(num_subplots / cols))

    fig, axes = plt.subplots(rows, cols, figsize=(4*cols, 3*rows))
    axes = axes.ravel()

    idx = 0
    idx = processar_exercicio1(imagens, axes, idx)
    idx = processar_exercicio2({"teste.tif": imagens["teste.tif"], "img_aluno.jpg": imagens["img_aluno.jpg"]}, axes, idx)
    idx = processar_exercicio3(axes, idx)
    idx = processar_exercicio4({"teste.tif": imagens["teste.tif"], "img_aluno.jpg": imagens["img_aluno.jpg"]}, axes, idx)

    for j in range(idx, len(axes)):
        axes[j].axis("off")

    plt.tight_layout()
    plt.savefig("resultados.png", dpi=200)
    plt.show()
