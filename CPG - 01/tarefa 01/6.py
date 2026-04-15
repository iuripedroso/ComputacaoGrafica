import cv2
import matplotlib.pyplot as plt
import numpy as np
from tkinter import Tk, filedialog


def selecionar_imagem():
    root = Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    caminho = filedialog.askopenfilename(
        title="Selecione uma imagem",
        filetypes=[("Imagens", "*.jpg *.jpeg *.png *.bmp *.tiff")]
    )
    root.destroy()
    return caminho


def calcular_area_perimetro_diametro(binaria):
    contornos, _ = cv2.findContours(binaria, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    img_contornos = cv2.cvtColor(binaria, cv2.COLOR_GRAY2BGR)
    cv2.drawContours(img_contornos, contornos, -1, (0, 0, 255), 2)
    cv2.imshow("Contornos detectados", img_contornos)
    cv2.waitKey(0)
    if cv2.getWindowProperty("Contornos detectados", cv2.WND_PROP_VISIBLE) >= 1:
        cv2.destroyWindow("Contornos detectados")


def mostrar_bit_planes(img):
    """Mostra os bit planes 5, 6 e 7 em tempo real lado a lado."""
    if len(img.shape) == 3:  # converte para grayscale
        img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    else:
        img_gray = img.copy()

    bit_planes = []
    for i in range(5, 8):
        bit_mask = 2 ** i
        plane = np.bitwise_and(img_gray, bit_mask)
        plane[plane > 0] = 255
        bit_planes.append(plane)

    # Combinar horizontalmente
    combinado = np.hstack(bit_planes)
    cv2.imshow("Bit Planes 5-7", combinado)


def interacao_tempo_real():
    caminho = selecionar_imagem()
    if not caminho:
        print("❌ Nenhum arquivo selecionado.")
        return

    img_original = cv2.imread(caminho)
    if img_original is None:
        print("❌ Erro ao carregar a imagem.")
        return

    img_atual = img_original.copy()
    cv2.namedWindow("Imagem Interativa")

    print("""
🎨 Comandos em tempo real:
g - Cinza
n - Negativo
b - Binário Otsu
r - Reset para original
h - Exibir histograma de cores (BGR)
d - Calcular área, perímetro e diâmetro (em binário)
p - Mostrar bit planes 5-7
q - Fechar
""")

    mostrar_planes = False

    while True:
        display_img = img_atual.copy()
        cv2.imshow("Imagem Interativa", display_img)

        if mostrar_planes:
            mostrar_bit_planes(img_atual)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('r'):
            img_atual = img_original.copy()
            mostrar_planes = False
            print("🔄 Reset para imagem original")
        elif key == ord('g'):
            img_atual = cv2.cvtColor(img_original, cv2.COLOR_BGR2GRAY)
            mostrar_planes = False
            print("🎨 Convertido para Cinza")
        elif key == ord('n'):
            img_atual = cv2.bitwise_not(img_original)
            mostrar_planes = False
            print("🌑 Convertido para Negativo")
        elif key == ord('b'):
            gray = cv2.cvtColor(img_original, cv2.COLOR_BGR2GRAY)
            _, img_atual = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            mostrar_planes = False
            print("⚪ Convertido para Binário (Otsu)")
        elif key == ord('h'):
            colors = ('b', 'g', 'r')
            plt.figure(figsize=(8,4))
            plt.title("Histograma de Cores (BGR)")
            plt.xlabel("Intensidade (0 - 255)")
            plt.ylabel("Número de Pixels")
            for i, color in enumerate(colors):
                hist = cv2.calcHist([img_atual], [i], None, [256], [0, 256])
                plt.plot(hist, color=color)
            plt.xlim([0, 256])
            plt.show()
            mostrar_planes = False
            print("📊 Histograma exibido")
        elif key == ord('d'):
            if len(img_atual.shape) == 3:
                gray = cv2.cvtColor(img_atual, cv2.COLOR_BGR2GRAY)
            else:
                gray = img_atual.copy()
            _, binaria = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            calcular_area_perimetro_diametro(binaria)
            mostrar_planes = False
        elif key == ord('p'):
            mostrar_planes = True

    cv2.destroyAllWindows()
    print("✅ Fechado")


if __name__ == "__main__":
    interacao_tempo_real()
