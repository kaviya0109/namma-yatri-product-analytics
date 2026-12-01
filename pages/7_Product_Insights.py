import streamlit as st
from analytics.core import overview, query
st.title('Product Insights & Recommendations')
k=overview().iloc[0]; peak=query("SELECT ROUND(100.0*AVG(status LIKE '%cancelled%'),1) c FROM ride_requests WHERE is_peak=1").iloc[0,0]
st.subheader('Peak marketplace reliability')
st.write(f"Synthetic peak-period cancellation is {peak}% and overall completion is {k.completion_rate}%. Test pickup progress, driver commitment prompts and reassignment for high-wait journeys.")
st.caption('This is a simulated dynamic finding, not evidence about Namma Yatri operations or customers.')
