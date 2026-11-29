"""BlindSpot - the whole demo in one app.

Run:   double-click start_demo.bat   (or: .venv/Scripts/python.exe -m streamlit run app.py)

  1 At the counter   - live camera, mic and the step-by-step result for each customer
  2 Merchant app     - what to stock, untapped revenue, restock order, match-day alert with Hindi voice
  3 Paytm office     - demand map across 200 shops + Brand Gap Report
  4 How Paytm earns  - the closing screen: money, why Paytm, privacy, cost
"""
import streamlit as st

import page_counter
import page_earn
import page_merchant
import page_paytm
import ui

st.set_page_config(page_title="BlindSpot", page_icon="🛒", layout="wide")
ui.apply_theme()
st.logo("assets/logo.svg", size="large")

page = st.navigation([
    st.Page(page_counter.render, title="1 · At the counter", icon=":material/videocam:", url_path="counter",
            default=True),
    st.Page(page_merchant.render, title="2 · Merchant app", icon=":material/storefront:", url_path="merchant"),
    st.Page(page_paytm.render, title="3 · Paytm office", icon=":material/map:", url_path="paytm"),
    st.Page(page_earn.render, title="4 · How Paytm earns", icon=":material/payments:", url_path="earn"),
], position="top")
page.run()
