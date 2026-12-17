CREATE TABLE events (id bigint, created_at date);
ALTER TABLE events RENAME COLUMN created_at TO event_time;
