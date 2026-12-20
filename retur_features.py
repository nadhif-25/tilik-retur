"""Transformasi deterministik yang sama di notebook dan Streamlit."""
import numpy as np
import pandas as pd

NUM = ['support_contact_count','order_amount_hike_pct','account_age_months',
       'estimated_monthly_spend_usd','product_weight_kg','promised_delivery_days',
       'warehouse_processing_hours']
CAT = ['customer_segment','order_priority','product_category','package_size',
       'order_value_band','payment_method','shipping_method']
FEATURES = NUM + CAT
NA_TOKENS = ['?', '-', 'tidak diisi', '']

def normalize(x):
    d = x.copy()
    for c in d.select_dtypes(exclude='number'):
        s = d[c].astype('string').str.strip().str.lower().str.replace(r'\s+', ' ', regex=True)
        d[c] = s.mask(s.isin(NA_TOKENS)).astype(object)
        d[c] = d[c].where(d[c].notna(), np.nan)
    return d

def clean(x):
    d = normalize(x[FEATURES])
    age = d['account_age_months'].astype('string').str.replace(r'\s*months?$', '', regex=True)
    d['account_age_months'] = age.replace({'<1':'0.5','>20':'21'})
    d['order_value_band'] = d['order_value_band'].replace({'oct-49':'10-49'})
    for c in NUM:
        v = pd.to_numeric(d[c], errors='coerce').astype(float)
        d[c] = v.where(v.ge(0) & np.isfinite(v))
    d['product_weight_kg'] = d.product_weight_kg.where(d.product_weight_kg.gt(0))
    d['warehouse_processing_hours'] = d.warehouse_processing_hours.where(
        d.warehouse_processing_hours.le(24*30))
    # Akun <1 bulan serta >20 bulan adalah kelompok, bukan pengukuran persis.
    d['account_age_months'] = d.account_age_months.clip(upper=21)
    d['new_account'] = (d.account_age_months <= 1).astype(float)
    d['hike_missing'] = d.order_amount_hike_pct.isna().astype(float)
    d['weight_log'] = np.log1p(d.pop('product_weight_kg'))
    d['support_log'] = np.log1p(d.pop('support_contact_count'))
    return d

MODEL_NUM = NUM[1:4] + NUM[5:] + ['new_account','hike_missing','weight_log','support_log']
