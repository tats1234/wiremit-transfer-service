-- Safe, fictional demonstration data only. Loaded by PostgreSQL on first volume creation.
INSERT INTO customers (id, name, email) VALUES
(1,'John Moyo','john@example.test'),(2,'Peter Dube','peter@example.test'),(3,'Sarah Ndlovu','sarah@example.test')
ON CONFLICT (id) DO NOTHING;
INSERT INTO recipients (id, customer_id, name) VALUES
(1,1,'Mary'),(2,1,'James'),(3,2,'David'),(4,3,'Grace')
ON CONFLICT (id) DO NOTHING;
INSERT INTO transfers (id,customer_id,recipient_id,amount,fee,total,status,created_at) VALUES
(1,1,1,100,3,103,'PENDING',CURRENT_TIMESTAMP-INTERVAL '2 hours'),
(2,1,2,50,2,52,'PAID',CURRENT_TIMESTAMP-INTERVAL '30 minutes'),
(3,2,3,66.67,2,68.67,'PENDING',CURRENT_TIMESTAMP-INTERVAL '90 minutes'),
(4,3,4,200,6,206,'FAILED',CURRENT_TIMESTAMP-INTERVAL '4 hours'),
(5,1,1,10,2,12,'CANCELLED',CURRENT_TIMESTAMP-INTERVAL '50 minutes'),
(6,2,3,300,9,309,'PAID',CURRENT_TIMESTAMP-INTERVAL '8 hours'),
(7,3,4,75,2.25,77.25,'PENDING',CURRENT_TIMESTAMP-INTERVAL '3 hours'),
(8,1,2,1000,30,1030,'PAID',CURRENT_TIMESTAMP-INTERVAL '12 hours'),
(9,2,3,120,3.60,123.60,'FAILED',CURRENT_TIMESTAMP-INTERVAL '70 hours'),
(10,1,1,25,2,27,'PENDING',CURRENT_TIMESTAMP)
ON CONFLICT (id) DO NOTHING;
SELECT setval(pg_get_serial_sequence('customers','id'), GREATEST((SELECT MAX(id) FROM customers),1));
SELECT setval(pg_get_serial_sequence('recipients','id'), GREATEST((SELECT MAX(id) FROM recipients),1));
SELECT setval(pg_get_serial_sequence('transfers','id'), GREATEST((SELECT MAX(id) FROM transfers),1));
