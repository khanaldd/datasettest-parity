# Seed woocommerce-12138
WP 6.8.1 + WooCommerce 9.9.5 + MariaDB 11.4 (compose.yml). Init (setup.sh):
made-up admin parity, prices-include-tax yes, calc taxes yes, round-at-subtotal
no, 10% standard tax US:CA (report omits rate; seed choice recorded),
$16 Parity Tax Product, application password generated at runtime into
parity-seed.json inside CI only. Reset per arm: harness deletes all orders.
