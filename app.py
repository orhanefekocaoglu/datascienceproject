import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Sağlık Sigortası Analizi",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

try:
    df = pd.read_csv("insurance.csv")
except FileNotFoundError:
    st.error("Hata: insurance.csv dosyası bulunamadı!")
    st.stop()

st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2966/2966334.png", width=100)
st.sidebar.title("Kontrol Paneli")
st.sidebar.write("Veriyi filtrelemek için aşağıdaki ayarları kullanın.")

st.sidebar.divider()

sigara_secimi = st.sidebar.radio("Sigara Kullanımı", ["Tümü", "Evet (Yes)", "Hayır (No)"])
bolge_secimi = st.sidebar.multiselect("Bölge Seçimi", df["region"].unique(), default=df["region"].unique())

df_filtered = df.query("region == @bolge_secimi")
if sigara_secimi == "Evet (Yes)":
    df_filtered = df_filtered[df_filtered["smoker"] == "yes"]
elif sigara_secimi == "Hayır (No)":
    df_filtered = df_filtered[df_filtered["smoker"] == "no"]

st.sidebar.info(f"Şu an {len(df_filtered)} müşterinin verisi analiz ediliyor.")
st.sidebar.markdown("---")
# İSİM BURAYA EKLENDİ
st.sidebar.caption("Hazırlayan: Orhan Efe Kocaoğlu")

st.title("🏥 Sağlık Sigortası Maliyet Analizi")
st.markdown("Bu proje, kişisel faktörlerin (BMI, Yaş, Sigara) sağlık harcamalarına etkisini analiz eder.")

tab1, tab2, tab3 = st.tabs(["Genel Bakış", "Detaylı Grafikler", "Veri Seti"])

with tab1:
    st.subheader("Özet İstatistikler")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Toplam Kişi", f"{len(df_filtered)}")
    col2.metric("Ortalama Yaş", f"{df_filtered['age'].mean():.1f} Yıl")
    col3.metric("Ortalama BMI", f"{df_filtered['bmi'].mean():.1f}")
    col4.metric("Ortalama Masraf", f"${df_filtered['charges'].mean():,.2f}", delta_color="inverse")
    
    st.divider()
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("### Cinsiyet Dağılımı")
        fig_pie = px.pie(df_filtered, names='sex', title='Cinsiyete Göre Müşteri Oranı', hole=0.4)
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col_b:
        st.markdown("### Bölgesel Dağılım")
        fig_bar_region = px.bar(
            df_filtered["region"].value_counts().reset_index(), 
            x="region", y="count", 
            title="Bölgelere Göre Kişi Sayısı",
            color="region"
        )
        st.plotly_chart(fig_bar_region, use_container_width=True)

with tab2:
    st.info("İpucu: Grafikleri yakınlaştırabilir (zoom) ve üzerine gelerek detayları görebilirsiniz.")
    
    st.markdown("### 1. Vücut Kitle İndeksi (BMI) ve Masraf İlişkisi")
    fig_scatter = px.scatter(
        df_filtered, 
        x="bmi", y="charges", 
        color="smoker", size="age", 
        hover_data=['sex', 'region'],
        title="Kilo Artışı Masrafları Nasıl Etkiliyor?",
        labels={"bmi": "BMI Skoru", "charges": "Yıllık Masraf ($)", "smoker": "Sigara Kullanımı"}
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### 2. Yaş Gruplarına Göre Dağılım")
        fig_hist = px.histogram(df_filtered, x="age", nbins=20, color="sex", title="Yaş Dağılımı Histogramı")
        st.plotly_chart(fig_hist, use_container_width=True)
        
    with c2:
        st.markdown("### 3. Sigaranın Maliyete Etkisi")
        fig_box = px.box(df_filtered, x="smoker", y="charges", color="sex", title="Sigara İçen vs İçmeyen")
        st.plotly_chart(fig_box, use_container_width=True)

with tab3:
    st.markdown("### Ham Veri İnceleme")
    st.write("Aşağıdaki tablodan verileri filtreleyebilir ve inceleyebilirsiniz.")
    st.dataframe(df_filtered, use_container_width=True)