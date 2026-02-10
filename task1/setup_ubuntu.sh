#!/bin/bash
# Run as root: sudo bash setup_ubuntu.sh

set -e

echo "=== Installing Apache + Python ==="
apt-get update
apt-get install -y apache2 python3

echo "=== Enabling CGI module ==="
a2enmod cgid

echo "=== Configuring Apache for CGI ==="
cat > /etc/apache2/conf-available/cgi-python.conf << 'EOF'
<Directory "/var/www/html">
    Options +ExecCGI
    AddHandler cgi-script .py
</Directory>
EOF
a2enconf cgi-python

echo "=== Copying app.py ==="
cp app.py /var/www/html/app.py
chmod +x /var/www/html/app.py

# Fix shebang to actual python path
PYTHON_PATH=$(which python3)
sed -i "1s|.*|#!${PYTHON_PATH}|" /var/www/html/app.py

echo "=== Restarting Apache ==="
systemctl restart apache2

echo "=== Done! Open http://localhost/app.py ==="
python3 --version
pip3 --version 2>/dev/null || echo "pip not found, install with: apt-get install python3-pip"
