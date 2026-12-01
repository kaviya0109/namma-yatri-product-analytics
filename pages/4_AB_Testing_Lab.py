import streamlit as st
from analytics.core import ab_test,experiment_stats
st.title('Statistical A/B Testing Lab'); st.warning('Simulated experiment, not a production A/B test.')
d=ab_test(); st.dataframe(d)
c1,c2,c3,c4=st.columns(4); n1=c1.number_input('Control sample',100,50000,5000); n2=c2.number_input('Treatment sample',100,50000,5000); p1=c3.number_input('Control conversion',.01,.99,.70); p2=c4.number_input('Treatment conversion',.01,.99,.72)
x=experiment_stats(n1,n2,p1,p2); st.json(x)
st.info('Ship only when statistical and practical significance, sample integrity, and guardrails all pass. Customer-level assignment may suffer marketplace interference; city/time-clustered experiments are alternatives.')
