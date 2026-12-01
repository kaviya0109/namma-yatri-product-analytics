-- Synthetic marketplace SQL portfolio; SQLite syntax. SQL Server: replace strftime/date with DATEPART/DATETRUNC/DATEADD.
-- Q01 aggregate completed rides
SELECT city,COUNT(*) rides FROM ride_requests WHERE status='completed' GROUP BY city;
-- Q02 CASE cancellation reason
SELECT CASE WHEN status LIKE '%cancelled%' THEN status ELSE 'other' END reason,COUNT(*) FROM ride_requests GROUP BY 1;
-- Q03 INNER JOIN assignments
SELECT r.ride_id,a.driver_id FROM ride_requests r JOIN driver_assignments a USING(ride_id);
-- Q04 LEFT JOIN payment reconciliation
SELECT r.ride_id FROM ride_requests r LEFT JOIN payments p USING(ride_id) WHERE r.status='completed' AND p.payment_id IS NULL;
-- Q05 self-style customer sequence ROW_NUMBER
SELECT user_id,ride_id,ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY requested_at) seq FROM ride_requests;
-- Q06 RANK fares
SELECT city,ride_id,RANK() OVER(PARTITION BY city ORDER BY fare DESC) r FROM ride_requests;
-- Q07 DENSE_RANK fares
SELECT city,ride_id,DENSE_RANK() OVER(PARTITION BY city ORDER BY fare DESC) r FROM ride_requests;
-- Q08 LAG prior wait
SELECT user_id,ride_id,LAG(pickup_wait_minutes) OVER(PARTITION BY user_id ORDER BY requested_at) prior_wait FROM ride_requests;
-- Q09 LEAD next ride
SELECT user_id,ride_id,LEAD(requested_at) OVER(PARTITION BY user_id ORDER BY requested_at) next_ride FROM ride_requests;
-- Q10 running total
SELECT date(requested_at) d,SUM(fare),SUM(SUM(fare)) OVER(ORDER BY date(requested_at)) FROM ride_requests GROUP BY 1;
-- Q11 rolling average
SELECT date(requested_at) d,AVG(COUNT(*)) OVER(ORDER BY date(requested_at) ROWS 6 PRECEDING) FROM ride_requests GROUP BY 1;
-- Q12 CTE city rate
WITH x AS (SELECT city,AVG(status='completed') rate FROM ride_requests GROUP BY 1) SELECT * FROM x;
-- Q13 subquery high fare
SELECT * FROM ride_requests WHERE fare>(SELECT AVG(fare) FROM ride_requests);
-- Q14 duplicates
SELECT ride_id,COUNT(*) FROM ride_requests GROUP BY 1 HAVING COUNT(*)>1;
-- Q15 missing values
SELECT * FROM ride_requests WHERE status!='unassigned' AND assigned_driver_id IS NULL;
-- Q16 DAU
SELECT date(requested_at),COUNT(DISTINCT user_id) FROM ride_requests GROUP BY 1;
-- Q17 WAU
SELECT strftime('%Y-%W',requested_at),COUNT(DISTINCT user_id) FROM ride_requests GROUP BY 1;
-- Q18 MAU
SELECT strftime('%Y-%m',requested_at),COUNT(DISTINCT user_id) FROM ride_requests GROUP BY 1;
-- Q19 first-request cohort
SELECT user_id,MIN(date(requested_at)) cohort FROM ride_requests GROUP BY 1;
-- Q20 D7 retained
WITH f AS (SELECT user_id,MIN(date(requested_at)) d FROM ride_requests GROUP BY 1) SELECT COUNT(DISTINCT r.user_id) FROM f JOIN ride_requests r USING(user_id) WHERE date(r.requested_at)=date(f.d,'+7 day');
-- Q21 funnel app opens
SELECT COUNT(DISTINCT ride_id) FROM product_events WHERE event_name='app_opened';
-- Q22 funnel completes
SELECT COUNT(DISTINCT ride_id) FROM product_events WHERE event_name='ride_completed';
-- Q23 peak performance
SELECT is_peak,AVG(status='completed') FROM ride_requests GROUP BY 1;
-- Q24 device mix
SELECT u.device_type,COUNT(*) FROM users u JOIN ride_requests r USING(user_id) GROUP BY 1;
-- Q25 driver fulfillment
SELECT assigned_driver_id,AVG(status='completed') FROM ride_requests WHERE assigned_driver_id IS NOT NULL GROUP BY 1;
-- Q26 reassignment comparison
SELECT reassigned,AVG(status='completed') FROM ride_requests GROUP BY 1;
-- Q27 ratings
SELECT rating,COUNT(*) FROM customer_feedback GROUP BY 1;
-- Q28 one-star complaints
SELECT category,COUNT(*) FROM customer_feedback WHERE rating=1 GROUP BY 1;
-- Q29 experiment balance
SELECT variant,COUNT(*) FROM experiment_assignments GROUP BY 1;
-- Q30 experiment primary metric
WITH f AS (SELECT r.*,ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY requested_at) rn FROM ride_requests r) SELECT e.variant,AVG(f.status='completed') FROM experiment_assignments e JOIN f USING(user_id) WHERE rn=1 GROUP BY 1;
