import streamlit as st, plotly.express as px
from analytics.core import query
st.title('Consumer Behaviour & Growth')
d=query("SELECT city, is_peak, ROUND(AVG(status LIKE '%cancelled%')*100,1) cancellation_pct, ROUND(AVG(pickup_wait_minutes),1) avg_wait, COUNT(*) rides FROM ride_requests GROUP BY 1,2")
st.plotly_chart(px.scatter(d,x='avg_wait',y='cancellation_pct',size='rides',color='city',symbol='is_peak',title='Waiting time and cancellation correlation'),use_container_width=True); st.dataframe(d)
