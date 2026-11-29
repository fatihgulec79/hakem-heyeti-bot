import streamlit as st
from google import genai
from PIL import Image
from docx import Document
import io

# Sayfa Ayarları
st.set_page_config(page_title="Bürokrasi Kalkanı - Tüketici Dilekçesi", page_icon="⚖️")
st.title("⚖️ 30 Saniyede Tüketici Hakem Heyeti Dilekçesi")
st.write("Faturanızı yükleyin veya sorununuzu yazın, e-Devlet (TÜBİS) uyumlu resmi dilekçeniz anında hazırlansın.")

# API Anahtarı (Streamlit Secrets'tan çekilir)
api_key = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

# Kullanıcı Girdileri
ad_soyad = st.text_input("Adınız Soyadınız")
tc_no = st.text_input("T.C. Kimlik Numaranız (İsteğe bağlı, dilekçede boş bırakılabilir)")
adres = st.text_area("Açık Adresiniz")
firma_adi = st.text_input("Şikayet Edilen Firma / Satıcı Adı")
sorun = st.text_area("Yaşadığınız Sorunu Kısaca Anlatın (Örn: 2 hafta önce aldığım telefon bozuldu, iade almıyorlar)")
fatura_gorsel = st.file_uploader("Fatura veya Ekran Görüntüsü Yükle (İsteğe bağlı)", type=["jpg", "jpeg", "png"])

if st.button("Dilekçeyi Oluştur"):
    if not ad_soyad or not firma_adi or not sorun:
        st.warning("Lütfen Ad Soyad, Firma Adı ve Sorun alanlarını doldurun.")
    else:
        with st.spinner("6502 sayılı Tüketici Kanunu'na göre dilekçeniz hazırlanıyor..."):
            prompt = f"""
            Sen Türk Tüketici Hukuku (6502 sayılı Tüketicinin Korunması Hakkında Kanun) konusunda uzman bir hukuk asistanısın.
            Aşağıdaki bilgilere ve (varsa) ekteki fatura görseline göre, Tüketici Hakem Heyeti Başkanlığı'na sunulmak üzere resmi, ciddi ve hukuki formatta bir başvuru dilekçesi yaz.
            
            Başvuran: {ad_soyad}
            T.C. No: {tc_no if tc_no else '[T.C. KİMLİK NO]'}
            Adres: {adres if adres else '[ADRES]'}
            Şikayet Edilen Firma: {firma_adi}
            Olay Özeti: {sorun}
            
            Kurallar:
            1. İlgili 6502 sayılı kanun maddelerine (ayıplı mal, seçimlik haklar, bedel iadesi/değişim vb.) mutlaka atıf yap.
            2. Fatura görseli yüklendiyse tarih, tutar ve ürün adını görselden okuyup dilekçeye ekle.
            3. Sadece dilekçe metnini üret, ekstra sohbet cümlesi ekleme.
            4. En alta 'e-Devlet (TÜBİS) Başvuru Adımları' başlığıyla 3 maddelik kısa rehber ekle.
            """
            
            icerik = [prompt]
            if fatura_gorsel:
                img = Image.open(fatura_gorsel)
                icerik.append(img)

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=icerik
            )
            
            dilekce_metni = response.text
            st.success("Dilekçeniz hazır!")
            st.text_area("Dilekçe Önizleme", dilekce_metni, height=400)

            # Word (.docx) Dosyası Oluşturma
            doc = Document()
            for paragraf in dilekce_metni.split('\n'):
                doc.add_paragraph(paragraf)
            
            buffer = io.BytesIO()
            doc.save(buffer)
            buffer.seek(0)

            st.download_button(
                label="📄 Resmi Dilekçeyi İndir (.docx)",
                data=buffer,
                file_name="Tuketici_Hakem_Heyeti_Dilekcesi.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
          
