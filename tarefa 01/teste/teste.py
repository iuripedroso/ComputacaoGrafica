import cv2
import numpy as np


# ========== 1. Conversão para tons de cinza ==========
def convert_to_gray(image_path):
    return cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)


# ========== 2. Negativo ==========
def generate_negative(image_path):
    img = cv2.imread(image_path)
    return 255 - img


# ========== 3. Contraste (min-max normalization) ==========
def adjust_contrast(image_path, c=0, d=255):
    img = cv2.imread(image_path).astype(np.float32)
    a, b = np.min(img), np.max(img)
    img_contrast = ((img - a) * ((d - c) / (b - a))) + c
    return np.uint8(np.clip(img_contrast, 0, 255))


# ========== 4. Log ==========
def log_transform(image_path):
    img = cv2.imread(image_path).astype(np.float32)
    R = np.max(img)
    C = 255 / np.log(1 + R)
    img_log = C * np.log(1 + img)
    return np.uint8(np.clip(img_log, 0, 255))


# ========== 5. Potência (Gamma) ==========
def gamma_transform(image_path, c=1.0, g=0.5):
    img = cv2.imread(image_path).astype(np.float32)
    img_norm = img / 255.0
    img_gamma = c * (img_norm ** g)
    return np.uint8(np.clip(img_gamma * 255, 0, 255))


# ========== 6. Bit Plane ==========
def bit_plane_slicing(image_path):
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    planes = []
    for i in range(8):
        bit_mask = 2 ** i
        plane = np.bitwise_and(img, bit_mask)
        plane[plane > 0] = 255
        planes.append(plane)
    return planes


# ========== 7. Equalização de histograma ==========
def histogram_equalization(image_path):
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    hist = cv2.calcHist([img], [0], None, [256], [0, 256]).flatten()
    cdf = np.cumsum(hist)
    cdf_min = np.min(cdf[np.nonzero(cdf)])
    equalized_values = np.round((cdf - cdf_min) / (img.size - cdf_min) * 255)
    return equalized_values[img].astype(np.uint8)


# ========== Função para organizar imagens lado a lado ==========
def stack_images(img_list, cols=4, size=(950, 702)):
    """
    Monta imagens em grade.
    - img_list: lista de imagens
    - cols: quantas imagens por linha
    - size: redimensionamento (w,h)
    """
    imgs_resized = []
    for img in img_list:
        if len(img.shape) == 2:  # grayscale → converter para 3 canais
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        img_resized = cv2.resize(img, size)
        imgs_resized.append(img_resized)

    # calcula quantas imagens faltam pra completar a grade
    total_imgs = len(imgs_resized)
    missing = (cols - (total_imgs % cols)) % cols

    # cria imagens pretas de "padding"
    if missing > 0:
        h, w = size[1], size[0]
        for _ in range(missing):
            imgs_resized.append(np.zeros((h, w, 3), dtype=np.uint8))

    rows = []
    for i in range(0, len(imgs_resized), cols):
        row = np.hstack(imgs_resized[i:i+cols])
        rows.append(row)

    grid = np.vstack(rows)
    return grid


if __name__ == "__main__":
    teste = "img_teste.jpg"
    unequalized = "unequalized.jpg"

    # Gera transformações
    imgs = []
    imgs.append(convert_to_gray(teste))          # Gray
    imgs.append(generate_negative(teste))        # Negativo
    imgs.append(adjust_contrast(teste))          # Contraste
    imgs.append(log_transform(teste))            # Log
    imgs.append(gamma_transform(teste))          # Gamma
    # imgs.extend(bit_plane_slicing(teste))        # Bit planes
    imgs.append(histogram_equalization(unequalized))  # Equalização

    # Monta tudo em grade
    final_img = stack_images(imgs, cols=4, size=(200, 200))

    # Salva resultado
    cv2.imwrite("todas_transformacoes.png", final_img)
    print("Imagem final salva como 'todas_transformacoes.png'")
