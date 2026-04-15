import cv2
from tkinter import Tk, filedialog

def interacao_tempo_real():
    # Seleciona a imagem
    root = Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    caminho = filedialog.askopenfilename(
        title="Selecione uma imagem",
        filetypes=[("Imagens", "*.jpg *.jpeg *.png *.bmp *.tiff")]
    )
    root.destroy()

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
q - Fechar
""")

    while True:
        cv2.imshow("Imagem Interativa", img_atual)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break
        elif key == ord('r'):
            img_atual = img_original.copy()
            print("🔄 Reset para imagem original")
        elif key == ord('g'):
            img_atual = cv2.cvtColor(img_original, cv2.COLOR_BGR2GRAY)
            print("🎨 Convertido para Cinza")
        elif key == ord('n'):
            img_atual = cv2.bitwise_not(img_original)
            print("🌑 Convertido para Negativo")
        elif key == ord('b'):
            gray = cv2.cvtColor(img_original, cv2.COLOR_BGR2GRAY)
            _, img_atual = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            print("⚪ Convertido para Binário (Otsu)")

    cv2.destroyAllWindows()
    print("✅ Fechado")
