# Inside the medfeed.listingrail.com TLS server block only.
location / {
    proxy_set_header Host medfeed.listingrail.com;
    proxy_set_header X-Forwarded-Proto https;
    proxy_pass http://unix:/run/medfeed/http.sock;
    proxy_read_timeout 85s;
    client_max_body_size 128k;
    access_log off;
}
