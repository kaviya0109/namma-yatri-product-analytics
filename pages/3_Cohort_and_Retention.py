import streamlit as st, pandas as pd, plotly.express as px
from analytics.core import query
st.title('Cohort & Retention')
d=query("""WITH firsts AS (SELECT user_id,date(MIN(requested_at)) cohort FROM ride_requests GROUP BY 1), a AS (SELECT r.user_id,f.cohort,CAST(julianday(date(r.requested_at))-julianday(f.cohort) AS INT) day FROM ride_requests r JOIN firsts f USING(user_id)) SELECT cohort, day, COUNT(DISTINCT user_id) active FROM a WHERE day IN (0,1,7,30) GROUP BY 1,2""")
base=d[d.day==0][['cohort','active']].rename(columns={'active':'base'}); d=d.merge(base,on='cohort'); d['retention_pct']=(100*d.active/d.base).round(1)
st.plotly_chart(px.line(d,x='cohort',y='retention_pct',color='day',title='Observed retention (future/unavailable periods omitted)'),use_container_width=True); st.dataframe(d)
st.caption('Cohorts are anchored to first ride request. Retention is descriptive correlation, not causal evidence.')
