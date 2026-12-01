import streamlit as st, plotly.express as px
from analytics.core import funnel
st.title('Funnel Analysis'); f=funnel(); f['conversion_pct']=(f.users/f.users.iloc[0]*100).round(1); f['drop_off']=f.users.shift(1)-f.users
st.plotly_chart(px.funnel(f,x='users',y='stage',title='Eligible ride journey funnel'),use_container_width=True); st.dataframe(f,use_container_width=True)
with st.expander('SQL methodology'): st.code("Ordered event journey is grouped by ride_id; duplicate event IDs are de-duplicated by COUNT(DISTINCT ride_id).")
