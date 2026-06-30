#!/bin/bash
set -e

echo "Downloading SPIRE for macOS..."
cd /Users/bhavnabhatnagar/fun-zone

# Try different download methods
if curl -L -o spire.tar.gz "https://github.com/spiffe/spire/releases/download/v1.10.0/spire-1.10.0-darwin-amd64.tar.gz"; then
    echo "Download completed"
else
    echo "Download failed, trying alternative URL..."
    curl -L -o spire.tar.gz "https://github.com/spiffe/spire/releases/download/v1.9.6/spire-1.9.6-darwin-amd64.tar.gz"
fi

# Check file size
FILE_SIZE=$(stat -f%z spire.tar.gz)
if [ "$FILE_SIZE" -lt 1000 ]; then
    echo "Error: Downloaded file is too small ($FILE_SIZE bytes)"
    echo "File contents:"
    cat spire.tar.gz
    exit 1
fi

echo "Extracting SPIRE..."
tar xzf spire.tar.gz

echo "SPIRE extracted successfully!"
ls -la spire-*/bin/
