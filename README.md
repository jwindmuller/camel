# Content and config for joaquin.windmuller.ca

This branch contains the content for the site and some setup guides for running in linode.

## Setup

This site is running in linode.

The github workflow at [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml) takes care of updating the site when this content branch gets pushes.

### Linode


Linode is setup using nginx as a reverse proxy that points to the site running in node on port 5000

#### nginx

Guide: https://www.linode.com/docs/guides/use-nginx-reverse-proxy/

The relevant config file for the reverse proxys is at `/etc/nginx/conf.d/joaquin.windmuller.ca.conf`:
```nginx
server {

  server_name joaquin.windmuller.ca;
  #server_name localhost;
  #server_name 170.187.179.92;

  location / {
      proxy_pass http://localhost:5000/;
      proxy_buffering off;
      proxy_set_header X-Real-IP $remote_addr;
  }

    listen [::]:443 ssl ipv6only=on; # managed by Certbot
    listen 443 ssl; # managed by Certbot
    ssl_certificate /etc/letsencrypt/live/joaquin.windmuller.ca/fullchain.pem; # managed by Certbot
    ssl_certificate_key /etc/letsencrypt/live/joaquin.windmuller.ca/privkey.pem; # managed by Certbot
    include /etc/letsencrypt/options-ssl-nginx.conf; # managed by Certbot
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem; # managed by Certbot

}
server {
    if ($host = joaquin.windmuller.ca) {
        return 301 https://$host$request_uri;
    } # managed by Certbot


  listen 80;
  listen [::]:80;

  server_name joaquin.windmuller.ca;
    return 404; # managed by Certbot


}
```

### Certbot

Guide: https://www.linode.com/docs/guides/enabling-https-using-certbot-with-nginx-on-ubuntu/

SSL certificates are managed with cerbot, follow the guide to set it up again (hopefully never happens). 

To renew the cerificate the following command worked:

`sudo certbot renew`

### Firewall

The linode is configured using `ufw` to not allow any incoming traffic except for http (nginx redirects to https), https, and ssh.

The expected output of a working uft is as follows:

```rb
sudo ufw status
Status: active

To                         Action      From
--                         ------      ----
22/tcp                     ALLOW       Anywhere
80/tcp                     ALLOW       Anywhere
443                        ALLOW       Anywhere
443/tcp                    ALLOW       Anywhere
22/tcp (v6)                ALLOW       Anywhere (v6)
80/tcp (v6)                ALLOW       Anywhere (v6)
443 (v6)                   ALLOW       Anywhere (v6)
443/tcp (v6)               ALLOW       Anywhere (v6)
```

#### Reseting all firewall rules

There's been some situations where the firewall got borked and I had to restart fresh, to achieve that use the following commands:

```sh
# Back up old rules
sudo iptables-save > /root/firewall.rules

# The meat
sudo iptables -X
sudo iptables -t nat -F
sudo iptables -t nat -X
sudo iptables -t mangle -F
sudo iptables -t mangle -X
sudo iptables -P INPUT ACCEPT
sudo iptables -P FORWARD ACCEPT
sudo iptables -P OUTPUT ACCEPT

# Restore old rules
sudo iptables-restore < /root/firewall.rules

```

### Fail2ban

Guide: https://www.linode.com/docs/guides/how-to-use-fail2ban-for-ssh-brute-force-protection/

Fail2ban is enabled for ssh to automatically block bots trying to get in. If you get locked yourself, use the LISH terminal in the linode management console.

To check the jail use this command

```sh
sudo fail2ban-client status sshd
```

