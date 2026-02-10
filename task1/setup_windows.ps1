# Run as Administrator in PowerShell
# Prerequisites: Apache installed (e.g., via Apache Lounge), Python installed

$ErrorActionPreference = "Stop"

# --- Adjust these paths to match your installation ---
$ApacheDir = "C:\Apache24"
$ApacheConf = "$ApacheDir\conf\httpd.conf"
$PythonExe = (Get-Command python).Source
$HtdocsDir = "$ApacheDir\htdocs"

Write-Host "=== Python path: $PythonExe ==="
python --version
pip --version

Write-Host "=== Copying app.py to $HtdocsDir ==="
Copy-Item "app.py" "$HtdocsDir\app.py" -Force

# Fix shebang line
$content = Get-Content "$HtdocsDir\app.py"
$content[0] = "#!$PythonExe"
$content | Set-Content "$HtdocsDir\app.py"

Write-Host "=== Configuring Apache for CGI ==="
$cgiConfig = @"

# Python CGI configuration
LoadModule cgid_module modules/mod_cgid.so
AddHandler cgi-script .py
<Directory "$HtdocsDir">
    Options +ExecCGI
</Directory>
"@

# Check if already configured
if (-not (Select-String -Path $ApacheConf -Pattern "cgi-script .py" -Quiet)) {
    Add-Content $ApacheConf $cgiConfig
    Write-Host "CGI config added to httpd.conf"
} else {
    Write-Host "CGI already configured"
}

# Also ensure mod_cgi is enabled (uncomment if commented)
(Get-Content $ApacheConf) -replace '#(LoadModule cgi_module)', '$1' | Set-Content $ApacheConf

Write-Host "=== Restarting Apache ==="
& "$ApacheDir\bin\httpd.exe" -k restart

Write-Host "=== Done! Open http://localhost/app.py ==="
