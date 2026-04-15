import cv2
from auxiliares import dft_image, idft_image, show_result

arara = cv2.imread("arara.png", 0)
mask = cv2.imread("arara_filtro.png", 0)
mask = cv2.resize(mask, (arara.shape[1], arara.shape[0])) / 255.0

F_arara = dft_image(arara)
F_arara_filt = F_arara * mask[:,:,None]
arara_filtered = idft_image(F_arara_filt)

show_result(arara, arara_filtered, "Arara original", "Arara filtrada (rejeita-banda)")
