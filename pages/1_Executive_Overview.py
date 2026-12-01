import streamlit as st, plotly.express as px
from analytics.core import overview, query
st.title('Executive Overview'); st.caption('Synthetic data only — dynamically calculated from SQLite.')
city=st.sidebar.selectbox('City',['All','Bengaluru','Mysuru','Tumakuru']); k=overview(city).iloc[0]
cols=st.columns(4)
for c,(label,key) in zip(cols,[('Ride requests','ride_requests'),('Completed rides','completed_rides'),('Active customers','active_customers'),('Completion rate','completion_rate')]): c.metric(label,f"{k[key]:,.0f}"+('%' if key=='completion_rate' else ''))
st.plotly_chart(px.line(query("SELECT date(requested_at) day, COUNT(*) rides FROM ride_requests GROUP BY 1"),x='day',y='rides',title='Daily ride requests'),use_container_width=True)
st.dataframe(query('SELECT city, COUNT(*) rides, ROUND(AVG(status=\'completed\')*100,1) completion_pct FROM ride_requests GROUP BY city'))
