import pytest
from analytics.core import initialise_database, query, funnel, experiment_stats

def test_reproducible_counts():
    c=initialise_database(force=True,seed=20261201)
    assert c['users']==10000 and c['drivers']==2000 and c['ride_requests']==50000 and c['product_events']>=250000

def test_referential_integrity():
    assert query('SELECT COUNT(*) FROM ride_requests r LEFT JOIN users u USING(user_id) WHERE u.user_id IS NULL').iloc[0,0]==0

def test_funnel_monotonic():
    assert all(funnel().users.diff().fillna(0)<=0)

def test_ab_statistics():
    x=experiment_stats(1000,1000,.5,.6)
    assert x['lift']==pytest.approx(.1) and x['p_value']<.01 and x['ci_low']>0
