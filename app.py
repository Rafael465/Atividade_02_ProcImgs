import streamlit as st
import cv2       as cv
import numpy     as np
from PIL  import Image
from io   import BytesIO

#Cabeçalho da página
st.set_page_config(page_title="Super Editor", layout="centered")
st.title("Super Editor")


file = st.file_uploader("Escolha uma imagem para editar!", type=["jpg", "jpeg", "png"])

if "show_camera" not in st.session_state:
    st.session_state.show_camera = False

if st.button("Tire uma foto com sua webcam."):
    st.session_state.show_camera = True

if st.session_state.show_camera:
    webcam = st.camera_input("Tire uma foto com sua webcam.")
    if webcam is not None:
        st.session_state.captured_image = webcam
        st.session_state.show_camera = False  # Oculta a câmera após capturar


def rotate(pil_image, angle):
    img = cv.cvtColor(np.array(pil_image), cv.COLOR_RGB2BGR)
    rows, cols = img.shape[:2]
    center = ((cols-1)/2.0,(rows-1)/2.0)
    m = cv.getRotationMatrix2D(center, angle, 1.0)
    res = cv.warpAffine(img, m, (cols, rows))

    return res
    #return cv.cvtColor(res, cv.COLOR_BGR2RGB)

def scale(img_bgr, sx, sy):
    return cv.resize(img_bgr, None, fx=sx, fy=sy, interpolation=cv.INTER_CUBIC)

def shear(img_bgr, c_v=0, c_h=0):
    rows, cols = img_bgr.shape[:2]

    m = np.float32([
        [1, -c_v, 0],
        [-c_h, 1, 0],
        [0, 0, 1]
    ])

    res = cv.warpPerspective(img_bgr, m, (cols, rows))
    return res

def edit_brightness(img_bgr, brightness_value):
    return cv.convertScaleAbs(img_bgr, alpha=1, beta=brightness_value)

def edit_contrast(img_bgr, contrast_value):
    alpha = 1 + (contrast_value / 100.0)
    return cv.convertScaleAbs(img_bgr, alpha=alpha, beta=0)

def log_transform(img_bgr):
    img_gray = cv.cvtColor(img_bgr, cv.COLOR_BGR2GRAY)
    c = 45
    log_t = c * np.log1p(img_gray.astype(np.float32))
    log_t = np.uint8(np.clip(log_t, 0, 255))
    return cv.cvtColor(log_t, cv.COLOR_GRAY2BGR)

def inv_transform(img_bgr):
    img_gray = cv.cvtColor(img_bgr, cv.COLOR_BGR2GRAY)
    c = 45
    inv_log = np.expm1(img_gray.astype(np.float32) / c)
    inv_log = np.uint8(np.clip(inv_log, 0, 255))
    return cv.cvtColor(inv_log, cv.COLOR_GRAY2BGR)

img = None

if file is not None:
    img = Image.open(file)
elif "captured_image" in st.session_state:
    img = Image.open(st.session_state.captured_image)

if img is not None:

    angle = st.slider("Rotação", min_value=-180, max_value=180, value=0)
    s = st.slider("Escala", min_value=0.1, max_value=3.0, value=1.0, step=0.1)
    c = st.slider("Cisalhamento", min_value=-1.0, max_value=1.0, value=0.0, step=0.1)
    brightness = st.slider("Brilho", min_value=-50, max_value=50, value=0)
    contrast = st.slider("Contraste", min_value=-50, max_value=50, value=0)
    transform = st.radio("Transformação de intensidade", ["Nenhuma", "Logarítmica", "Inversa"])
    aply_negativ = st.toggle("Negativo", value=False)

    rotated_img = rotate(img, angle)
    scaled_img = scale(rotated_img, s, s)
    sheared_img = shear(scaled_img, c, c)
    bright_img = edit_brightness(sheared_img, brightness)
    contrast_img = edit_contrast(bright_img, contrast)

    if transform == "Logarítmica":
        contrast_img = log_transform(contrast_img)
    elif transform == "Inversa":
        contrast_img = inv_transform(contrast_img)

    if aply_negativ:
        contrast_img = cv.bitwise_not(contrast_img)
    
    img_rgb = cv.cvtColor(contrast_img, cv.COLOR_BGR2RGB)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Original")
        st.image(img, use_container_width=True)

    with col2:
        st.subheader("Editada")
        st.image(img_rgb, use_container_width=True)

    if len(contrast_img.shape) == 2:  # imagem em preto e branco (1 canal)
        img_rgb = cv.cvtColor(contrast_img, cv.COLOR_GRAY2RGB)
    else:
        img_rgb = cv.cvtColor(contrast_img, cv.COLOR_BGR2RGB)

    img_pil = Image.fromarray(img_rgb)
    buf = BytesIO()
    img_pil.save(buf, format="PNG")
    byte_im = buf.getvalue()

    st.download_button("Download Image", data=byte_im, file_name="Imagem editada.png", mime="image/png" )