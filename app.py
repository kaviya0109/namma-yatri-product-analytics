import streamlit as st
from analytics.core import initialise_database
st.set_page_config(page_title='Namma Yatri Analytics Lab',page_icon='🛺',layout='wide')
initialise_database()
st.sidebar.title('Namma Yatri')
st.sidebar.caption('Product Analytics & Experimentation Lab')
st.sidebar.warning('All operational data shown is synthetic; no Namma Yatri data is used.')
st.title('Namma Yatri — Product Analytics & Experimentation Lab')
st.write('Use the pages in the sidebar to explore SQL-backed marketplace metrics, retention, experimentation, data quality, and product recommendations.')
st.info('Reliable Pickup is a proposed product concept. The results are simulated and do not validate real-world product behaviour.')
