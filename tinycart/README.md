# tinycart

Checkout logic for a tiny shop: prices, quantities, coupons and a balance check.

```
node cart.js order.json 50
```

The attacker controls the order file and nothing else. The shop should never lose money, and an order it can't price must be rejected.
