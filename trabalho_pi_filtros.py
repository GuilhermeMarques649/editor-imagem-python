import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk

# Funções dos efeitos
def aplicar_cinza(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

def aplicar_negativo(img):
    return cv2.bitwise_not(img)

def aplicar_desfoque(img, intensidade):
    if intensidade <= 0:
        return img
    # garantir kernel ímpar
    k = int(intensidade)
    if k % 2 == 0:
        k += 1
    return cv2.GaussianBlur(img, (k, k), 0)

def aplicar_brilho(img, valor):
    return cv2.convertScaleAbs(img, alpha=1, beta=int(valor))

def aplicar_contraste(img, valor):
    alpha = float(valor) / 50.0  # 50 -> alpha 1.0
    return cv2.convertScaleAbs(img, alpha=alpha, beta=0)

#Variáveis globais de imagem
original = None
scale = 1.0
img_width = 0
img_height = 0

#PhotoImage para Tkinter
def cv2_to_tk(img):
    #Conversão BRG para RGB
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    pil = Image.fromarray(img_rgb)
    return ImageTk.PhotoImage(pil)

#Atualizar imagem exibida
def atualizar_imagem(*args):
    global original, scale, img_width, img_height

    if original is None:
        return

    temp = original.copy()

    #Aplicar efeitos conforme variáveis
    if cinza_val.get():
        temp = aplicar_cinza(temp)
        temp = cv2.cvtColor(temp, cv2.COLOR_GRAY2BGR)

    if negativo_val.get():
        temp = aplicar_negativo(temp)

    if desfoque_val.get() > 0:
        temp = aplicar_desfoque(temp, desfoque_val.get())

    if brilho_val.get() != 0:
        temp = aplicar_brilho(temp, brilho_val.get())

    temp = aplicar_contraste(temp, contraste_val.get())

    #Redimensionar para a área de preview
    h, w = temp.shape[:2]
    resized = cv2.resize(temp, (int(w * scale), int(h * scale)))

    imgtk = cv2_to_tk(resized)
    lbl_img.imgtk = imgtk
    lbl_img.configure(image=imgtk, text="")

#Selecionar imagem
def selecionar_imagem():
    global original, img_width, img_height, scale

    caminho = filedialog.askopenfilename(
        title="Selecione uma imagem",
        filetypes=[("Imagens", "*.jpg *.jpeg *.png *.bmp"), ("Todos os arquivos", "*.*")]
    )
    if not caminho:
        return

    img = cv2.imread(caminho)
    if img is None:
        messagebox.showerror("Erro", "❌ Erro ao carregar imagem!")
        return

    original = img
    img_height, img_width = original.shape[:2]
    max_w, max_h = 800, 600  # tamanho de preview máximo
    scale = min(max_w / img_width, max_h / img_height, 1.0)

    atualizar_imagem()

#Salvar imagem com efeitos aplicados
def salvar_imagem():
    global original
    if original is None:
        messagebox.showwarning("Atenção", " Nenhuma imagem carregada.")
        return

    temp = original.copy()

    if cinza_val.get():
        temp = aplicar_cinza(temp)
        temp = cv2.cvtColor(temp, cv2.COLOR_GRAY2BGR)
    if negativo_val.get():
        temp = aplicar_negativo(temp)
    if desfoque_val.get() > 0:
        temp = aplicar_desfoque(temp, desfoque_val.get())
    if brilho_val.get() != 0:
        temp = aplicar_brilho(temp, brilho_val.get())
    temp = aplicar_contraste(temp, contraste_val.get())

    caminho_saida = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("Imagem PNG", "*.png"), ("JPEG", "*.jpg"), ("Todos os arquivos", "*.*")]
    )
    if caminho_saida:
        cv2.imwrite(caminho_saida, temp)
        messagebox.showinfo("✅ Sucesso", f"Imagem salva em:\n{caminho_saida}")

#Resetar sliders
def resetar():
    cinza_val.set(0)
    negativo_val.set(0)
    desfoque_val.set(0)
    brilho_val.set(0)
    contraste_val.set(50)
    if original is None:
        lbl_img.configure(image="", text="🖼 Selecione uma imagem")

    else:
        atualizar_imagem()

#Criar a interface
root = tk.Tk()
root.title("Editor de Imagem")
root.geometry("1280x720")
root.configure(bg="#f5f5f5")
root.resizable(False, False)

#Layout
frame_topo = tk.Frame(root, bg="#f5f5f5")
frame_topo.pack(fill=tk.BOTH, expand=True)

frame_botoes = tk.Frame(root, bg="#f5f5f5", height=80)
frame_botoes.pack(fill=tk.X, side=tk.BOTTOM)

frame_img = tk.Frame(frame_topo, bg="#f2f2f2", width=850, height=640)
frame_img.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

frame_controles = tk.Frame(frame_topo, bg="#f5f5f5", width=430)
frame_controles.pack(side=tk.RIGHT, fill=tk.Y)

#Label da imagem
lbl_img = tk.Label(frame_img, text="🖼 Selecione uma imagem", font=("Segoe UI", 16, "bold"),
                   bg="#f2f2f2", fg="#666", compound=tk.CENTER)
lbl_img.pack(expand=True)

#Variáveis dos sliders
cinza_val = tk.IntVar(value=0)
negativo_val = tk.IntVar(value=0)
desfoque_val = tk.IntVar(value=0)
brilho_val = tk.IntVar(value=0)
contraste_val = tk.IntVar(value=50)

#Criar sliders com trace
def criar_slider(nome, var, frm, to_, largura=300):
    container = tk.Frame(frame_controles, bg="#f5f5f5")
    container.pack(pady=8, padx=12, fill=tk.X)
    lbl = tk.Label(container, text=nome, bg="#f5f5f5", font=("Segoe UI", 10, "bold"))
    lbl.pack(anchor="w")
    sld = tk.Scale(container, from_=frm, to=to_, variable=var, orient=tk.HORIZONTAL, length=largura)
    sld.pack(fill=tk.X)
    # trace para atualizar
    var.trace_add("write", atualizar_imagem)

#Criar sliders
titulo = tk.Label(frame_controles, text="⚙️ Ajustes de Imagem", font=("Segoe UI", 12, "bold"), bg="#f5f5f5")
titulo.pack(pady=10)
criar_slider("Cinza (0/1)", cinza_val, 0, 1, largura=380)
criar_slider("Negativo (0/1)", negativo_val, 0, 1, largura=380)
criar_slider("Desfoque (0-25)", desfoque_val, 0, 25, largura=380)
criar_slider("Brilho (-100 a 100)", brilho_val, -100, 100, largura=380)
criar_slider("Contraste (0-200)", contraste_val, 0, 200, largura=380)

#Botões
btn_salvar = tk.Button(
    frame_botoes,
    text="💾 Salvar Imagem",
    font=("Segoe UI", 11, "bold"),
    bg="#000000", fg="white",
    activebackground="#333333",
    relief="flat", width=18, height=2,
    command=salvar_imagem
)
btn_salvar.pack(side=tk.LEFT, expand=True, padx=20, pady=10)

btn_selecionar = tk.Button(
    frame_botoes,
    text="🖼 Selecionar Imagem",
    font=("Segoe UI", 11, "bold"),
    bg="#0080ff", fg="white",
    activebackground="#0066cc",
    relief="flat", width=18, height=2,
    command=selecionar_imagem
)
btn_selecionar.pack(side=tk.LEFT, expand=True, padx=20, pady=10)

btn_reset = tk.Button(
    frame_botoes,
    text="🔄 Resetar",
    font=("Segoe UI", 11, "bold"),
    bg="#dddddd", fg="black",
    activebackground="#bbbbbb",
    relief="flat", width=18, height=2,
    command=resetar
)
btn_reset.pack(side=tk.RIGHT, expand=True, padx=20, pady=10)

#Bind para ESC fechar
root.bind("<Escape>", lambda e: root.destroy())

#Loop
root.mainloop()
