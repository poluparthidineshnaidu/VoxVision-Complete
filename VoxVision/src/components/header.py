import streamlit as st
import base64

def header_home():

    logo_path="C:\\Users\\dines\\Downloads\\voxvision-logo.png"
    with open(logo_path, "rb") as image_file:
        logo_base64 = base64.b64encode(image_file.read()).decode()

    logo_url = f"data:image/png;base64,{logo_base64}"


    st.markdown(f"""
        <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; margin-bottom:30px; margin-top:30px">
            <img src='{logo_url}' style='width:220px; height:220px; object-fit:contain;'/>
            <h1 style='text-align:center; color:#E0E3FF; margin-top:-2rem; line-height:0.9'>VOX<br/>VISION</h1>
        <div>

                """,unsafe_allow_html=True)


def header_dashboard():

    logo_path="C:\\Users\\dines\\Downloads\\voxvision-logo.png"
    with open(logo_path, "rb") as image_file:
        logo_base64 = base64.b64encode(image_file.read()).decode()
    
    logo_url = f"data:image/png;base64,{logo_base64}"
    

    st.markdown(f"""
        <div style="display:flex; align-items:center; justify-content:center; gap:10px">
            <img src='{logo_url}' style='width:100px; height:100px; object-fit:contain;'/>
            <h2 style='text-align:left; color:#5865F2'>VOX<br/>VISION</h2>
        <div>

                """,unsafe_allow_html=True)
