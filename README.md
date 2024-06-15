# Content and config for joaquin.windmuller.ca

This branch contains the content for the site and some setup guides for running in linode.

## Setup

This site is running in linode.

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


## Deploying updates

The github workflow at [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml) takes care of updating the site when this content branch gets pushes.

For security reasons the site runs from the home directory of an user that is not a sudoer.
```sh
$ ls -l
total 8
-rwxrwxr-x  1 deployer deployer  134 Jun 14 18:55 deploy.sh
drwxrwxr-x 11 deployer deployer 4096 Feb 14 20:59 joaquin.windmuller.ca
```

The deploy workflow runs `deploy.sh`:

```sh
source .bashrc
cd joaquin.windmuller.ca
git fetch
git reset --hard origin/content
forever stopall
forever start camel.js
```

The content of `.bashrc` (not sure if needed):

```sh
# ~/.bashrc: executed by bash(1) for non-login shells.
# see /usr/share/doc/bash/examples/startup-files (in the package bash-doc)
# for examples

# If not running interactively, don't do anything
case $- in
    *i*) ;;
      *) return;;
esac

# don't put duplicate lines or lines starting with space in the history.
# See bash(1) for more options
HISTCONTROL=ignoreboth

# append to the history file, don't overwrite it
shopt -s histappend

# for setting history length see HISTSIZE and HISTFILESIZE in bash(1)
HISTSIZE=1000
HISTFILESIZE=2000

# check the window size after each command and, if necessary,
# update the values of LINES and COLUMNS.
shopt -s checkwinsize

# If set, the pattern "**" used in a pathname expansion context will
# match all files and zero or more directories and subdirectories.
#shopt -s globstar

# make less more friendly for non-text input files, see lesspipe(1)
[ -x /usr/bin/lesspipe ] && eval "$(SHELL=/bin/sh lesspipe)"

# set variable identifying the chroot you work in (used in the prompt below)
if [ -z "${debian_chroot:-}" ] && [ -r /etc/debian_chroot ]; then
    debian_chroot=$(cat /etc/debian_chroot)
fi

# set a fancy prompt (non-color, unless we know we "want" color)
case "$TERM" in
    xterm-color|*-256color) color_prompt=yes;;
esac

# uncomment for a colored prompt, if the terminal has the capability; turned
# off by default to not distract the user: the focus in a terminal window
# should be on the output of commands, not on the prompt
#force_color_prompt=yes

if [ -n "$force_color_prompt" ]; then
    if [ -x /usr/bin/tput ] && tput setaf 1 >&/dev/null; then
	# We have color support; assume it's compliant with Ecma-48
	# (ISO/IEC-6429). (Lack of such support is extremely rare, and such
	# a case would tend to support setf rather than setaf.)
	color_prompt=yes
    else
	color_prompt=
    fi
fi

if [ "$color_prompt" = yes ]; then
    PS1='${debian_chroot:+($debian_chroot)}\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ '
else
    PS1='${debian_chroot:+($debian_chroot)}\u@\h:\w\$ '
fi
unset color_prompt force_color_prompt

# If this is an xterm set the title to user@host:dir
case "$TERM" in
xterm*|rxvt*)
    PS1="\[\e]0;${debian_chroot:+($debian_chroot)}\u@\h: \w\a\]$PS1"
    ;;
*)
    ;;
esac

# enable color support of ls and also add handy aliases
if [ -x /usr/bin/dircolors ]; then
    test -r ~/.dircolors && eval "$(dircolors -b ~/.dircolors)" || eval "$(dircolors -b)"
    alias ls='ls --color=auto'
    #alias dir='dir --color=auto'
    #alias vdir='vdir --color=auto'

    alias grep='grep --color=auto'
    alias fgrep='fgrep --color=auto'
    alias egrep='egrep --color=auto'
fi

# colored GCC warnings and errors
#export GCC_COLORS='error=01;31:warning=01;35:note=01;36:caret=01;32:locus=01:quote=01'

# some more ls aliases
alias ll='ls -alF'
alias la='ls -A'
alias l='ls -CF'

# Add an "alert" alias for long running commands.  Use like so:
#   sleep 10; alert
alias alert='notify-send --urgency=low -i "$([ $? = 0 ] && echo terminal || echo error)" "$(history|tail -n1|sed -e '\''s/^\s*[0-9]\+\s*//;s/[;&|]\s*alert$//'\'')"'

# Alias definitions.
# You may want to put all your additions into a separate file like
# ~/.bash_aliases, instead of adding them here directly.
# See /usr/share/doc/bash-doc/examples in the bash-doc package.

if [ -f ~/.bash_aliases ]; then
    . ~/.bash_aliases
fi

# enable programmable completion features (you don't need to enable
# this, if it's already enabled in /etc/bash.bashrc and /etc/profile
# sources /etc/bash.bashrc).
if ! shopt -oq posix; then
  if [ -f /usr/share/bash-completion/bash_completion ]; then
    . /usr/share/bash-completion/bash_completion
  elif [ -f /etc/bash_completion ]; then
    . /etc/bash_completion
  fi
fi


export NVM_DIR="$HOME/.nvm"

export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"  # This loads nvm
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"  # This loads nvm bash_completion
```