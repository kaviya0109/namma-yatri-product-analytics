from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable
import numpy as np
import pandas as pd
from scipy.stats import norm
from statsmodels.stats.power import NormalIndPower

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "namma_yatri_synthetic.sqlite"
SEED = 20261201

def connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def _choice(rng, values, n, p=None): return rng.choice(values, size=n, p=p)

def initialise_database(force: bool = False, seed: int = SEED) -> dict:
    """Create deterministic synthetic marketplace data. It is never real operational data."""
    tables = ['users','drivers','sessions','ride_requests','driver_assignments','product_events','payments','customer_feedback','experiment_assignments']
    if DB_PATH.exists() and not force:
        # A failed generation can leave an empty SQLite file; regenerate instead of
        # treating it as a healthy database.
        with connection() as con:
            found = {row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if set(tables).issubset(found):
                return {t: int(pd.read_sql_query(f'SELECT COUNT(*) n FROM {t}', con).iloc[0,0]) for t in tables}
        DB_PATH.unlink()
    if DB_PATH.exists(): DB_PATH.unlink()
    rng = np.random.default_rng(seed); con = connection()
    start = pd.Timestamp('2026-01-01', tz='UTC')
    n_users, n_drivers, n_rides = 10_000, 2_000, 50_000
    users = pd.DataFrame({'user_id':np.arange(1,n_users+1), 'signup_at':start + pd.to_timedelta(rng.integers(0,150,n_users),unit='D'), 'city':_choice(rng,['Bengaluru','Mysuru','Tumakuru'],n_users,[.72,.18,.10]), 'device_type':_choice(rng,['Android','iOS'],n_users,[.78,.22])})
    drivers = pd.DataFrame({'driver_id':np.arange(1,n_drivers+1),'city':_choice(rng,['Bengaluru','Mysuru','Tumakuru'],n_drivers,[.72,.18,.10]),'joined_at':start-pd.to_timedelta(rng.integers(1,365,n_drivers),unit='D')})
    ride_user = rng.integers(1,n_users+1,n_rides); created = start + pd.to_timedelta(rng.integers(0,180*24*60,n_rides),unit='m')
    city = users.set_index('user_id').loc[ride_user,'city'].to_numpy(); hour = pd.DatetimeIndex(created).hour; peak=np.isin(hour,[8,9,10,17,18,19,20])
    treatment = (ride_user % 2 == 0); accepted=rng.random(n_rides)<np.where(peak,.76,.86)
    # Deliberately mixed effect: treatment is mildly positive only for successful reassignment paths.
    nonfulfil=(rng.random(n_rides)<np.where(peak,.13,.075)) & accepted; reassigned=nonfulfil & (rng.random(n_rides)<np.where(treatment,.62,.42)); driver_cancel=nonfulfil & ~reassigned
    user_cancel=(rng.random(n_rides)<np.where(peak,.10,.055)) & accepted & ~driver_cancel
    completed=accepted & ~driver_cancel & ~user_cancel
    status=np.where(completed,'completed',np.where(~accepted,'unassigned',np.where(driver_cancel,'driver_cancelled','customer_cancelled')))
    wait=np.where(accepted, rng.gamma(3,2,n_rides)+peak*3, np.nan); fare=np.where(completed, rng.uniform(55,380,n_rides), 0).round(2)
    rides=pd.DataFrame({'ride_id':np.arange(1,n_rides+1),'user_id':ride_user,'requested_at':created,'city':city,'is_peak':peak.astype(int),'status':status,'assigned_driver_id':np.where(accepted,rng.integers(1,n_drivers+1,n_rides),np.nan),'pickup_wait_minutes':wait,'fare':fare,'reassigned':reassigned.astype(int)})
    sessions=pd.DataFrame({'session_id':np.arange(1,70_001),'user_id':rng.integers(1,n_users+1,70_000),'started_at':start+pd.to_timedelta(rng.integers(0,180*24*60,70_000),unit='m')})
    assignments=rides[accepted][['ride_id','assigned_driver_id','requested_at']].rename(columns={'assigned_driver_id':'driver_id','requested_at':'assigned_at'}).copy(); assignments['arrived_at']=assignments['assigned_at']+pd.to_timedelta(rides.loc[accepted,'pickup_wait_minutes'].fillna(0).values,unit='m'); assignments['assignment_status']=np.where(rides.loc[accepted,'status'].eq('completed'),'arrived','cancelled')
    events=[]
    for r in rides.itertuples():
        base=pd.Timestamp(r.requested_at); sid=int(r.ride_id % 70000)+1
        for name,offset in [('app_opened',-3),('destination_entered',-1),('ride_requested',0)]: events.append((name,sid,r.user_id,r.ride_id,base+pd.Timedelta(minutes=offset)))
        if pd.notna(r.assigned_driver_id): events.append(('driver_assigned',sid,r.user_id,r.ride_id,base+pd.Timedelta(minutes=1)))
        if r.status=='completed':
            events += [('driver_arrived',sid,r.user_id,r.ride_id,base+pd.Timedelta(minutes=float(r.pickup_wait_minutes))),('ride_completed',sid,r.user_id,r.ride_id,base+pd.Timedelta(minutes=float(r.pickup_wait_minutes)+15))]
    eventdf=pd.DataFrame(events,columns=['event_name','session_id','user_id','ride_id','event_at']); eventdf.insert(0,'event_id',np.arange(1,len(eventdf)+1))
    # Preserve all journey events. The event total is therefore approximate, as
    # specified, rather than risking invalid truncation of a customer journey.
    extra=max(0,250_000-len(eventdf))
    if extra:
        extra_df=pd.DataFrame({'event_id':np.arange(len(eventdf)+1,len(eventdf)+extra+1),'event_name':'screen_view','session_id':rng.integers(1,70_001,extra),'user_id':rng.integers(1,n_users+1,extra),'ride_id':np.nan,'event_at':start+pd.to_timedelta(rng.integers(0,180*24*60,extra),unit='m')})
        eventdf=pd.concat([eventdf,extra_df],ignore_index=True)
    payments=rides[completed][['ride_id','fare']].rename(columns={'fare':'amount'}).copy(); payments.insert(0,'payment_id',np.arange(1,len(payments)+1)); payments['paid_at']=rides.loc[completed,'requested_at'].values
    feedback=pd.DataFrame({'feedback_id':np.arange(1,5001),'user_id':rng.integers(1,n_users+1,5000),'ride_id':rng.integers(1,n_rides+1,5000),'rating':_choice(rng,[1,2,3,4,5],5000,[.14,.10,.16,.25,.35]),'feedback_at':start+pd.to_timedelta(rng.integers(0,180*24*60,5000),unit='m'),'category':_choice(rng,['driver_reliability','price','app','other'],5000,[.27,.18,.15,.40])})
    eligible=np.unique(ride_user); experiments=pd.DataFrame({'assignment_id':np.arange(1,len(eligible)+1),'user_id':eligible,'experiment_name':'reliable_pickup','variant':np.where(eligible%2==0,'treatment','control'),'assigned_at':start+pd.Timedelta(days=30)})
    for name,df in {'users':users,'drivers':drivers,'sessions':sessions,'ride_requests':rides,'driver_assignments':assignments,'product_events':eventdf,'payments':payments,'customer_feedback':feedback,'experiment_assignments':experiments}.items(): df.to_sql(name,con,index=False)
    con.execute('CREATE INDEX idx_events_ride ON product_events(ride_id,event_at)'); con.execute('CREATE INDEX idx_rides_user ON ride_requests(user_id,requested_at)'); con.commit(); con.close()
    return initialise_database()

def query(sql: str, params: Iterable=()) -> pd.DataFrame:
    initialise_database();
    with connection() as con: return pd.read_sql_query(sql,con,params=params)

def overview(city='All') -> pd.DataFrame:
    where='' if city=='All' else ' WHERE city = ?'; params=[] if city=='All' else [city]
    return query(f'''SELECT COUNT(*) ride_requests, SUM(status='completed') completed_rides,
    COUNT(DISTINCT user_id) active_customers, ROUND(100.0*AVG(assigned_driver_id IS NOT NULL),1) acceptance_rate,
    ROUND(100.0*AVG(status='completed'),1) completion_rate, ROUND(100.0*AVG(status LIKE '%cancelled%'),1) cancellation_rate,
    ROUND(AVG(pickup_wait_minutes),1) avg_pickup_wait, ROUND(SUM(fare),0) gbv, ROUND(AVG(NULLIF(fare,0)),1) abv FROM ride_requests {where}''',params)

def funnel() -> pd.DataFrame:
    return query("""SELECT stage, COUNT(DISTINCT ride_id) users FROM (SELECT ride_id,'1 App opened' stage FROM product_events WHERE event_name='app_opened' UNION ALL SELECT ride_id,'2 Destination entered' FROM product_events WHERE event_name='destination_entered' UNION ALL SELECT ride_id,'3 Ride requested' FROM product_events WHERE event_name='ride_requested' UNION ALL SELECT ride_id,'4 Driver assigned' FROM product_events WHERE event_name='driver_assigned' UNION ALL SELECT ride_id,'5 Driver arrived' FROM product_events WHERE event_name='driver_arrived' UNION ALL SELECT ride_id,'6 Ride completed' FROM product_events WHERE event_name='ride_completed') GROUP BY stage ORDER BY stage""")

def ab_test() -> pd.DataFrame:
    return query("""WITH first_eligible AS (SELECT r.*, ROW_NUMBER() OVER(PARTITION BY r.user_id ORDER BY r.requested_at) rn FROM ride_requests r) SELECT e.variant,COUNT(*) n,SUM(f.status='completed') conversions,AVG(f.status='completed') conversion_rate,AVG(f.pickup_wait_minutes) avg_wait FROM experiment_assignments e JOIN first_eligible f ON f.user_id=e.user_id AND f.rn=1 GROUP BY e.variant""")

def experiment_stats(n_c,n_t,p_c,p_t,alpha=.05,power=.8):
    se=np.sqrt(p_c*(1-p_c)/n_c+p_t*(1-p_t)/n_t); diff=p_t-p_c; z=diff/se if se else 0; p=2*norm.sf(abs(z)); ci=(diff-norm.ppf(1-alpha/2)*se,diff+norm.ppf(1-alpha/2)*se)
    pooled=(p_c*n_c+p_t*n_t)/(n_c+n_t); actual_power=NormalIndPower().power(effect_size=diff/np.sqrt(max(pooled*(1-pooled),1e-9)),nobs1=n_c,alpha=alpha,ratio=n_t/n_c)
    return {'lift':diff,'p_value':p,'ci_low':ci[0],'ci_high':ci[1],'power':actual_power,'srm':abs(n_c/(n_c+n_t)-.5)>.03}
