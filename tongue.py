import streamlit as st
import cv2
import numpy as np
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import io

# १. इमेज फिल्टर्स (लाईट आणि स्पष्टतेसाठी)
def apply_pro_filters(img):
    img_array = np.array(img)
    lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
    cl = clahe.apply(l)
    limg = cv2.merge((cl,a,b))
    final_img = cv2.cvtColor(limg, cv2.COLOR_LAB2RGB)
    return final_img

# २. कलर अनालिसिस (रंग ओळखणे)
def analyze_color(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    h, w, _ = hsv.shape
    center_roi = hsv[h//3:2*h//3, w//3:2*w//3]
    avg_h = np.mean(center_roi[:,:,0])
    avg_s = np.mean(center_roi[:,:,1])
    avg_v = np.mean(center_roi[:,:,2])

    if avg_s < 50: return "Pale"
    if 0 <= avg_h <= 10 or 160 <= avg_h <= 180:
        return "Deep Red" if avg_v < 180 else "Pink/Normal"
    if 120 <= avg_h <= 150: return "Purple/Stasis"
    return "Normal"

# ३. टेक्सचर अनालिसिस (भेगा आणि पोत शोधणे)
def analyze_texture(img):
    img_array = np.array(img)
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    edge_density = np.sum(edges > 0) / edges.size
    
    texture_type = "Cracks/Rough" if edge_density > 0.04 else "Smooth"
    return texture_type, edges

# ४. डायग्नोस्टिक इंजिन
def diagnose_tongue(color, texture):
    reports = []
    if color == "Deep Red": reports.append("🔴 तीव्र उष्णता (Full Heat): शरीरातील अंतर्गत जळजळ.")
    elif color == "Pale": reports.append("⚪ रक्तक्षय (Qi Deficiency): ऊर्जा किंवा रक्ताची कमतरता.")
    elif color == "Purple/Stasis": reports.append("🟣 Blood Stasis: रक्ताभिसरणात अडथळा.")
    else: reports.append("✅ साधारण रंग: प्राथमिक आरोग्य संतुलित दिसते.")

    if texture == "Cracks/Rough": reports.append("🧩 भेगा (Cracks): शरीरात ओलावा किंवा Yin ची कमतरता.")
    else: reports.append("✅ मऊ पोत: पचन संस्था सुस्थितीत असल्याचे लक्षण.")
    return reports

# ५. PDF जनरेटर
def create_pdf(results, color, texture):
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    p.setFont("Helvetica-Bold", 20)
    p.drawString(100, 780, "Tongue-Expert Pro Analysis Report")
    p.setFont("Helvetica", 12)
    p.drawString(100, 750, f"Detected Color: {color}")
    p.drawString(100, 730, f"Detected Texture: {texture}")
    p.line(100, 720, 500, 720)
    
    y = 690
    for r in results:
        clean_text = r.encode('ascii', 'ignore').decode('ascii') # Emoji काढण्यासाठी
        p.drawString(100, y, f"- {clean_text}")
        y -= 25
    
    p.drawString(100, 50, "Note: Engineering Project - Not a Medical Substitute.")
    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer

# ६. मुख्य UI (Streamlit)
st.set_page_config(page_title="Tongue-Expert Pro", layout="wide")
st.title("👅 Tongue-Expert Pro: AI Diagnostic System")
st.sidebar.header("पर्याय निवडा")

choice = st.sidebar.radio("इमेज सोर्स:", ["कॅमेरा वापरा", "गॅलरीतून निवडा"])

if choice == "कॅमेरा वापरा":
    uploaded_file = st.camera_input("जीभेचा स्पष्ट फोटो काढा")
else:
    uploaded_file = st.file_uploader("जीभेचा फोटो अपलोड करा", type=['jpg', 'png', 'jpeg'])

if uploaded_file:
    raw_img = Image.open(uploaded_file)
    processed_img = apply_pro_filters(raw_img)
    
    # विश्लेषण
    color_res = analyze_color(processed_img)
    text_res, edge_map = analyze_texture(processed_img)
    final_results = diagnose_tongue(color_res, text_res)

    col1, col2 = st.columns(2)
    with col1:
        st.image(processed_img, caption="प्रक्रिया केलेली इमेज", use_container_width=True)
        st.image(edge_map, caption="Texture Edge Detection Map", use_container_width=True)
    
    with col2:
        st.subheader("📋 आरोग्य विश्लेषण")
        st.write(f"**रंग:** {color_res} | **पोत:** {text_res}")
        for r in final_results:
            st.info(r)
        
        pdf_data = create_pdf(final_results, color_res, text_res)
        st.download_button("📄 PDF रिपोर्ट डाउनलोड करा", pdf_data, "Report.pdf", "application/pdf")

st.sidebar.warning("सूचना: हे सॉफ्टवेअर केवळ इंजिनीअरिंग प्रोजेक्टसाठी आहे.")