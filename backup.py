import streamlit as st
import cv2       as cv
import numpy     as np
from PIL  import Image

st.set_page_config(page_title="Super Editor", layout="centered")
st.title("Super Editor")

file = st.file_uploader("Escolha uma imagem para editar!", type=["jpg", "jpeg", "png"])

select_webcam = st.button("Tire uma foto com sua webcam.")

def rotate(pil_image, angle):
    img = cv.cvtColor(np.array(pil_image), cv.COLOR_RGB2BGR)
    rows, cols = img.shape[:2]
    center = ((cols-1)/2.0,(rows-1)/2.0)
    m = cv.getRotationMatrix2D(center, angle, 1.0)
    res = cv.warpAffine(img, m, (cols, rows))

    return cv.cvtColor(res, cv.COLOR_BGR2RGB)

img = None

if select_webcam:
    webcam = st.camera_input("Tire uma foto com sua webcam.")
    
    if webcam is not None:
        img = Image.open(webcam)
        #st.image(img)

elif file is not None:
    img = Image.open(file)
    #st.image(img)

if img is not None:
    st.subheader("123")
    angle = st.slider("Rotação", min_value=-180, max_value=180, value=0)

    rotated_img = rotate(img, angle)

    st.image(rotated_img, caption="Imagem rotacionada", use_column_width=True)