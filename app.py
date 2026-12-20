"""Jalankan dengan streamlit run app.py dari folder proyek."""
import json
from pathlib import Path
import pandas as pd
import streamlit as st
import joblib
from retur_features import FEATURES

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='Tilik Retur',page_icon='📦',layout='wide')
@st.cache_resource
def load():
    return joblib.load(ROOT/'model.joblib'),json.loads((ROOT/'info.json').read_text(encoding='utf-8'))
model, info = load()
metrics = pd.read_csv(ROOT/'hasil.csv')
r = metrics[(metrics.model==info['name']) & (metrics.skenario==info['stage'])].iloc[0]
st.markdown("""<style>
.block-container{max-width:1160px;padding-top:2.5rem;padding-bottom:3rem}
.hero{background:#0b3c3a;color:#fff;padding:26px 32px;border-radius:18px;margin:8px 0 18px}
.hero b{letter-spacing:2px;color:#abe6ce;font-size:12px}
.hero h1{color:#fff;font-size:2.35rem;line-height:1.22;padding:8px 0}
.hero p{color:#e0f5eb;margin:0;max-width:700px}
[data-testid="stMetric"]{border:1px solid #93a7a94a;padding:12px 16px;border-radius:12px}
</style><div class="hero"><b>TILIK RETUR &nbsp; / &nbsp; OPERASIONAL PESANAN</b>
<h1>Pesanan mana yang perlu ditinjau?</h1><p>Gunakan informasi yang tersedia sebelum pelanggan mengajukan retur. Hasil membantu tim menentukan prioritas layanan.</p></div>""",unsafe_allow_html=True)
a,b=st.tabs(['Periksa pesanan','Evaluasi model'])
labels={'customer_segment':'Segmen pelanggan','order_priority':'Prioritas',
        'product_category':'Kategori produk','package_size':'Ukuran paket',
        'order_value_band':'Rentang nilai pesanan','payment_method':'Pembayaran',
        'shipping_method':'Layanan pengiriman','support_contact_count':'Kontak layanan',
        'order_amount_hike_pct':'Kenaikan nilai pesanan','account_age_months':'Usia akun',
        'estimated_monthly_spend_usd':'Belanja per bulan','product_weight_kg':'Berat produk',
        'promised_delivery_days':'Estimasi pengiriman','warehouse_processing_hours':'Proses gudang'}
def pick(c,default):
    values=info['options'][c]
    return st.selectbox(labels[c],values,index=values.index(default) if default in values else 0,
                        format_func=lambda s:s.title().replace('Paypal','PayPal'))
with a:
    st.caption('Gunakan contoh atau sesuaikan seluruh isian. Hanya hitung kontak yang sudah terjadi sebelum permintaan retur.')
    mode=st.radio('Contoh pesanan',['Tanpa keluhan','Kontak berulang'],horizontal=True)
    flag=mode=='Kontak berulang'
    with st.form('input'+str(flag)):
        l,m,n=st.columns(3,gap='medium')
        row={}
        with l:
            st.markdown('#### Pelanggan')
            row['customer_segment']=pick('customer_segment','consumer')
            row['account_age_months']=st.number_input('Usia akun (bulan)',0.0,1200.0,1.0 if flag else 15.0,0.5,help='Masukkan 0,5 bila kurang dari sebulan. Di atas 20 bulan dikelompokkan bersama.')
            row['support_contact_count']=st.number_input('Kontak sebelum retur',0,100,5 if flag else 0)
            row['estimated_monthly_spend_usd']=st.number_input('Belanja bulanan (USD)',0.0,100000.0,240.0)
            row['order_amount_hike_pct']=st.number_input('Kenaikan nilai pesanan (%)',0.0,1000.0,11.0 if flag else 22.0,0.5)
        with m:
            st.markdown('#### Transaksi')
            row['product_category']=pick('product_category','electronics')
            row['order_value_band']=pick('order_value_band','100-499')
            row['payment_method']=pick('payment_method','credit card')
            row['order_priority']=pick('order_priority','normal')
            row['product_weight_kg']=st.number_input('Berat (kg)',0.01,1000.0,1.25,0.1)
        with n:
            st.markdown('#### Pengiriman')
            row['package_size']=pick('package_size','medium')
            row['shipping_method']=pick('shipping_method','standard')
            row['promised_delivery_days']=st.number_input('Estimasi waktu (hari)',0,365,7 if flag else 3)
            row['warehouse_processing_hours']=st.number_input('Pemrosesan gudang (jam)',0.0,720.0,22.0 if flag else 6.0,0.5)
        go=st.form_submit_button('Periksa risiko retur',type='primary',use_container_width=True)
    if go:
        x=pd.DataFrame([row],columns=FEATURES)
        risk=float(model.predict_proba(x)[0,1])
        result=int(model.predict(x)[0])
        if result:
            st.warning('Prediksi 1 · Berpotensi mengajukan retur. Tinjau kendala dan tawarkan bantuan.')
        else:
            st.success('Prediksi 0 · Tidak diprediksi mengajukan retur. Lanjutkan layanan rutin.')
        st.progress(risk,text=f'Skor kelas retur {risk:.3f}  ·  Ambang 0,50')
        st.caption('Skor berbobot belum dikalibrasi. Jangan membacanya sebagai persentase pasti atau menggunakannya untuk menolak pengajuan.')
        if row['support_contact_count']>10 or row['promised_delivery_days']>15 or row['warehouse_processing_hours']>50 or not 11<=row['order_amount_hike_pct']<=30:
            st.info('Beberapa input berada di luar pola umum pelatihan. Perlu pemeriksaan manual.')
with b:
    st.subheader(info['name']+'  ·  '+info['stage'])
    st.caption(f"Validasi lima fold pada {info['n_train']:,} pola latih. Evaluasi pada {info['n_test']:,} pola uji.")
    for col,c in zip(st.columns(4),['accuracy','precision','recall','F1']):
        col.metric(c.capitalize(),f'{r[c]:.1%}')
    st.write(f"Dari {r.TP+r.FN} retur, {r.TP} terdeteksi dan {r.FN} terlewat. Ada {r.FP} peringatan keliru.")
    st.markdown('#### Fitur yang paling membantu model')
    rank=pd.read_csv(ROOT/'pengaruh.csv').head(6)
    rank['fitur']=rank.fitur.map(labels)
    st.bar_chart(rank.set_index('fitur').delta_F1,horizontal=True,color='#187667')
    st.caption('Penurunan F1 rata-rata saat nilai fitur diacak. Ini bukan ukuran sebab-akibat.')
    st.info(f"F1 validasi {info['cv']:.3f}. Tanpa informasi jumlah kontak, F1 menjadi {info['without']:.3f}. Waktu kontak harus diverifikasi sebelum penggunaan nyata.")
    with st.expander('Lihat sembilan eksperimen'):
        st.dataframe(metrics.round(4),hide_index=True)
        st.caption('Direct hanya untuk pembanding. Alasan retur dan umpan balik pelanggan tidak dipakai dalam aplikasi.')
st.divider()
st.caption('Ahmad Nadhif · Bimbingan Karir Data Science 2026/2027 · Prototipe pembelajaran')
