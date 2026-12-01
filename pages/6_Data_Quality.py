import streamlit as st, pandas as pd
from analytics.core import query
st.title('Data Quality Monitoring')
st.caption('Clean metrics exclude intentionally corrupted demonstration records.')
checks=[('Duplicate ride IDs',"SELECT COUNT(*) n FROM (SELECT ride_id FROM ride_requests GROUP BY 1 HAVING COUNT(*)>1)"),('Duplicate event IDs',"SELECT COUNT(*) n FROM (SELECT event_id FROM product_events GROUP BY 1 HAVING COUNT(*)>1)"),('Missing customers',"SELECT COUNT(*) n FROM ride_requests WHERE user_id IS NULL"),('Invalid status',"SELECT COUNT(*) n FROM ride_requests WHERE status NOT IN ('completed','unassigned','driver_cancelled','customer_cancelled')"),('Payment mismatch',"SELECT COUNT(*) n FROM payments p LEFT JOIN ride_requests r USING(ride_id) WHERE r.status!='completed'")]
d=pd.DataFrame([{'rule':a,'anomalies':int(query(b).iloc[0,0]),'severity':'High','sql':b} for a,b in checks]); st.metric('Data quality score',f"{100-20*d.anomalies.gt(0).sum():.0f}%"); st.dataframe(d,use_container_width=True)
