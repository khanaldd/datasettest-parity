#!/bin/bash
# Seed: WP 6.8.1 + WooCommerce 9.9.5, tax-inclusive $16 product, 10% standard
# rate (report omits rate; 10% is the seed choice, recorded in seed.md).
# Made-up disposable account only.
echo SETUP_START
cd /var/www/html
if [ ! -f wp-cli.phar ]; then
  curl -sL -o wp-cli.phar https://github.com/wp-cli/wp-cli/releases/download/v2.12.0/wp-cli-2.12.0.phar
fi
WP="php wp-cli.phar --allow-root"
# Wait for wordpress container to populate the shared volume
for i in $(seq 1 60); do [ -f wp-includes/version.php ] && break; sleep 2; done
ls
if [ ! -f wp-config.php ]; then
  $WP config create --dbname=wordpress --dbuser=wordpress \
    --dbpass=parity-madeup-db-pass --dbhost=db --skip-check --extra-php <<'PHP'
define('WP_ENVIRONMENT_TYPE', 'local');
if (!empty($_SERVER['HTTP_HOST'])) {
    define('WP_HOME', 'http://' . $_SERVER['HTTP_HOST']);
    define('WP_SITEURL', 'http://' . $_SERVER['HTTP_HOST']);
}
PHP
fi
for i in $(seq 1 60); do php -r 'exit(@mysqli_connect("db","wordpress","parity-madeup-db-pass","wordpress")?0:1);' && break; sleep 2; done
if ! $WP core is-installed; then
  $WP core install --url=http://127.0.0.1:12938 --title=ParityWoo \
    --admin_user=parity --admin_password=parity-madeup-pass-123 \
    --admin_email=parity@example.invalid --skip-email
fi
$WP rewrite structure '/%postname%/' --hard || true
$WP plugin install woocommerce --version=9.9.5 --activate
$WP theme activate twentytwentyfive || true
# Store + tax settings: prices entered inclusive of tax (report step 1)
$WP option update woocommerce_default_country 'US:CA'
$WP option update woocommerce_store_address '1 Parity Way'
$WP option update woocommerce_store_city 'Parity City'
$WP option update woocommerce_store_postcode '90001'
$WP option update woocommerce_currency 'USD'
$WP option update woocommerce_calc_taxes 'yes'
$WP option update woocommerce_prices_include_tax 'yes'
$WP option update woocommerce_tax_based_on 'billing'
$WP option update woocommerce_default_customer_address 'base'
$WP option update woocommerce_tax_round_at_subtotal 'no'
$WP option update woocommerce_price_num_decimals '2'
$WP option update woocommerce_task_list_hidden 'yes'
$WP option update woocommerce_onboarding_profile '{"skipped":true}' --format=json || true
# 10% standard tax rate for US:CA
$WP wc tax create --country=US --state=CA --rate=10 --name='Standard' \
  --priority=1 --compound=0 --shipping=0 --user=parity || true
$WP wc tax list --user=parity || true
# $16 tax-inclusive product (report example)
PID=$($WP wc product create --name='Parity Tax Product' --type=simple \
  --regular_price=16 --tax_status=taxable --tax_class=standard \
  --status=publish --user=parity --porcelain)
echo "PRODUCT_ID=$PID"
$WP wc product get $PID --user=parity || true
# Application password for harness API readback (runtime-generated, disposable;
# served only inside this CI job so harness can read it; never committed)
APP_PW=$($WP user application-password create parity ci-harness --porcelain)
php -r 'file_put_contents("/var/www/html/parity-seed.json", json_encode(["product_id"=>(int)$argv[1],"app_password"=>$argv[2]]));' "$PID" "$APP_PW"
$WP core version; $WP plugin list
echo SETUP_DONE
