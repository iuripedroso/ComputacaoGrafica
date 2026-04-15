from camera import abrir_camera
from imagens_tempo_real import interacao_tempo_real
from camera_tempo_real import camera_interativa

def menu():
    while True:
        print("\n=== MENU PRINCIPAL ===")
        print("1 - Abrir câmera (normal)")
        print("2 - Câmera interativa em tempo real")
        print("3 - Interação em tempo real com imagem carregada")
        print("q - Sair")

        opcao = input("Escolha uma opção: ").lower().strip()

        if opcao == '1':
            abrir_camera()
        elif opcao == '2':
            camera_interativa()
        elif opcao == '3':
            interacao_tempo_real()
        elif opcao == 'q':
            print("Encerrando o programa...")
            break
        else:
            print("Opção inválida. Tente novamente.")

if __name__ == "__main__":
    menu()
