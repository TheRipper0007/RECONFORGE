#!/bin/bash
set -e
export PATH=$PATH:/root/go/bin

go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest
go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
go install github.com/projectdiscovery/katana/cmd/katana@latest
go install github.com/lc/gau/v2/cmd/gau@latest
go install github.com/tomnomnom/waybackurls@latest
go install github.com/tomnomnom/assetfinder@latest
go install github.com/OJ/gobuster/v3@latest
go install -v github.com/owasp-amass/amass/v4/...@master

# Move all binaries to /usr/local/bin
find /root/go/bin -type f -executable -exec mv {} /usr/local/bin/ \;

# Now nuclei is in /usr/local/bin, so this works
nuclei -update-templates