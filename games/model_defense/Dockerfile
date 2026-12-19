FROM nginx:stable-alpine

RUN apk add --no-cache certbot gettext \
    && rm -f /etc/nginx/conf.d/default.conf

COPY web/ /usr/share/nginx/html/
COPY nginx-game.conf nginx-https.conf start-nginx.sh /opt/model-defense/

STOPSIGNAL SIGTERM
ENTRYPOINT ["/bin/sh", "/opt/model-defense/start-nginx.sh"]
