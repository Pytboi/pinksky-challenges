"use strict";
// tinycart: checkout logic for a very small shop. Money is in euros.

const PRICES = { sticker: 1.1, mug: 9.9, shirt: 19.9, poster: 7.25 };
const COUPONS = { SAVE10: 10, WELCOME20: 20, FRIENDS30: 30 };

function lineTotal(item) {
  const price = PRICES[item.sku];
  if (price === undefined) throw new Error(`unknown item: ${item.sku}`);
  const qty = parseInt(item.qty);
  if (qty > 100) throw new Error("too many of one item");
  return price * qty;
}

function applyCoupons(total, codes) {
  const used = new Set();
  let discount = 0;
  for (const code of codes) {
    if (used.has(code)) throw new Error(`coupon already used: ${code}`);
    used.add(code);
    const percent = COUPONS[code.trim().toUpperCase()];
    if (!percent) throw new Error(`unknown coupon: ${code}`);
    discount += percent;
  }
  return total - (total * discount) / 100;
}

function checkout(order, balance) {
  let total = 0;
  for (const item of order.items) total += lineTotal(item);
  total = applyCoupons(total, order.coupons || []);
  if (total > balance) throw new Error("not enough balance");
  return { paid: total, balance: balance - total, items: order.items };
}

module.exports = { lineTotal, applyCoupons, checkout };

if (require.main === module) {
  const [file, balance] = process.argv.slice(2);
  if (!file || !balance) {
    console.error("usage: node cart.js order.json BALANCE");
    process.exit(2);
  }
  const order = JSON.parse(require("fs").readFileSync(file, "utf8"));
  try {
    console.log(JSON.stringify(checkout(order, Number(balance)), null, 2));
  } catch (err) {
    console.error(`rejected: ${err.message}`);
    process.exit(1);
  }
}
