#!/bin/sh
set -eu

domain=${MODEL_DEFENSE_DOMAIN:?set MODEL_DEFENSE_DOMAIN}
email=${MODEL_DEFENSE_EMAIL:?set MODEL_DEFENSE_EMAIL}
if ! printf '%s\n' "$domain" | grep -Exq '([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}'; then
    printf '%s\n' 'MODEL_DEFENSE_DOMAIN must be a DNS name without https:// or a path.' >&2
    exit 1
fi

cert_dir="/etc/letsencrypt/live/$domain"
webroot=/var/www/certbot
config_dir=/opt/model-defense
https_config=/etc/nginx/conf.d/game-https.conf

has_certificate() {
    [ -s "$cert_dir/fullchain.pem" ] && [ -s "$cert_dir/privkey.pem" ]
}

render_config() {
    envsubst '${MODEL_DEFENSE_DOMAIN}' < "$config_dir/$1" > "$2"
}

shutdown() {
    if [ -n "${certificate_job:-}" ]; then
        kill "$certificate_job" 2>/dev/null || true
    fi
    nginx -s quit 2>/dev/null || true
    wait "$nginx_job" 2>/dev/null || true
    exit 0
}

mkdir -p "$webroot"
render_config nginx-game.conf /etc/nginx/conf.d/game-http.conf
if has_certificate; then
    render_config nginx-https.conf "$https_config"
fi

nginx -t
nginx -g 'daemon off;' &
nginx_job=$!
trap shutdown TERM INT

(
    if ! has_certificate; then
        until certbot certonly --webroot -w "$webroot" --cert-name "$domain" \
            -d "$domain" -m "$email" --agree-tos --non-interactive --keep-until-expiring; do
            printf '%s\n' 'Certificate request failed. Check DNS and port 80. Next try in one hour.' >&2
            sleep 3600
        done
        render_config nginx-https.conf "$https_config"
        nginx -t && nginx -s reload || exit 1
    fi

    while :; do
        certbot renew --cert-name "$domain" --quiet --deploy-hook 'nginx -s reload' || true
        sleep 43200
    done
) &
certificate_job=$!

wait "$nginx_job"
