-- Local demonstration: four different outcomes for referencing columns.
CREATE TABLE public.customers (
  id bigint PRIMARY KEY
);
CREATE TABLE public.orders (
  id bigint,
  customer_id bigint NOT NULL REFERENCES public.customers(id),
  created_at timestamp
);
ALTER TABLE ONLY public.orders ADD CONSTRAINT orders_pk PRIMARY KEY (id);
CREATE INDEX orders_customer ON public.orders (customer_id, created_at);

CREATE TABLE public.tickets (
  id bigint PRIMARY KEY,
  customer_id bigint REFERENCES public.customers(id),
  active boolean NOT NULL
);
CREATE INDEX active_tickets ON public.tickets (customer_id) WHERE active;

CREATE TABLE public.notes (
  customer_id bigint REFERENCES public.customers(id),
  label text
);
CREATE INDEX label_1 ON public.notes (label);
CREATE INDEX label_2 ON public.notes (label);

CREATE TABLE public.tags (
  id bigint PRIMARY KEY,
  customer_id bigint REFERENCES public.customers(id)
);
CREATE INDEX tags_known ON public.tags (customer_id) WHERE customer_id IS NOT NULL;
