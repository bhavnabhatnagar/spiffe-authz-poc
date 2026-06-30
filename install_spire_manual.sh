#!/bin/bash
# SPIRE Installation - Simple Manual Helper
set -e

cd /Users/bhavnabhatnagar/fun-zone

echo "🔧 SPIRE Installation Helper"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Detect architecture
ARCH=$(uname -m)
echo "Your Mac: $(uname -m)"
if [ "$ARCH" = "arm64" ]; then
    echo "Type: Apple Silicon (M1/M2/M3)"
    echo ""
    echo "⚠️  Note: Some SPIRE versions don't have native arm64 builds."
    echo "   We'll use the Intel version which works via Rosetta."
    SPIRE_ARCH="darwin-amd64"
else
    echo "Type: Intel Mac"
    SPIRE_ARCH="darwin-amd64"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Step 1: Download SPIRE manually"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Open this URL in your browser:"
echo "   👉 https://github.com/spiffe/spire/releases/tag/v1.9.6"
echo ""
echo "2. Scroll down to 'Assets'"
echo ""
echo "3. Download this file:"
echo "   📦 spire-1.9.6-darwin-amd64.tar.gz"
echo ""
echo "4. The file will download to ~/Downloads/"
echo ""

read -p "Press ENTER after you've downloaded the file..."

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Step 2: Moving and extracting..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Look for the file
DOWNLOAD_FILE=$(ls ~/Downloads/spire-*-darwin-*.tar.gz 2>/dev/null | head -1)

if [ -z "$DOWNLOAD_FILE" ]; then
    echo "❌ Could not find SPIRE download in ~/Downloads/"
    echo ""
    echo "Please manually run:"
    echo "  cp ~/Downloads/spire-1.9.6-darwin-amd64.tar.gz /Users/bhavnabhatnagar/fun-zone/"
    echo "  cd /Users/bhavnabhatnagar/fun-zone"
    echo "  tar xzf spire-*.tar.gz"
    exit 1
fi

echo "Found: $DOWNLOAD_FILE"
echo "Moving to current directory..."
cp "$DOWNLOAD_FILE" ./spire.tar.gz

echo "Extracting..."
tar xzf spire.tar.gz

# Find the directory
SPIRE_DIR=$(ls -d spire-*/ 2>/dev/null | head -1)
SPIRE_DIR=${SPIRE_DIR%/}

if [ -z "$SPIRE_DIR" ]; then
    echo "❌ Extraction failed"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ SPIRE Installed Successfully!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Location: /Users/bhavnabhatnagar/fun-zone/${SPIRE_DIR}"
echo ""

# Verify binaries
if [ -f "${SPIRE_DIR}/bin/spire-server" ]; then
    chmod +x ${SPIRE_DIR}/bin/*
    echo "Version: $(${SPIRE_DIR}/bin/spire-server --version 2>&1 | head -1)"
else
    echo "❌ Binaries not found"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Next Steps:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Start SPIRE Server (in background):"
echo "   cd ${SPIRE_DIR}"
echo "   ./bin/spire-server run -config conf/server/server.conf &"
echo ""
echo "2. Start SPIRE Agent (in another terminal):"
echo "   cd ${SPIRE_DIR}"  
echo "   sudo ./bin/spire-agent run -config conf/agent/agent.conf &"
echo ""
echo "3. Wait 5 seconds, then register a workload:"
echo "   ./bin/spire-server entry create \\"
echo "     -spiffeID spiffe://example.org/workload/backend \\"
echo "     -parentID spiffe://example.org/spire/agent/x509pop/\$(hostname) \\"
echo "     -selector unix:uid:\$(id -u)"
echo ""
echo "4. Set environment variable:"
echo "   export SPIFFE_ENDPOINT_SOCKET=unix:///tmp/spire-agent/public/api.sock"
echo ""
echo "5. Start the authorization service:"
echo "   cd /Users/bhavnabhatnagar/fun-zone"
echo "   python3 run.py"
echo ""
