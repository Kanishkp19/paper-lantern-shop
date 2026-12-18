# Paper Lantern Shop

A small online shop that sells paper lanterns, written in plain Python.

> **This is sample data.** The shop, the people and the dates in the history are made up.
> It exists to demonstrate Catch Me Up, a Jira app that explains code.

## Run the tests

```
python -m unittest discover -s tests -t .
```

## Where things are

- `shop/api.py`: what the website calls
- `shop/catalog.py`: products and stock
- `shop/basket.py` and `shop/pricing.py`: what the customer is buying, and what it costs
- `shop/orders.py` and `shop/payments.py`: placing an order, taking the money and giving refunds
- `shop/auth.py`: logging in
- `shop/storage.py`: the database
