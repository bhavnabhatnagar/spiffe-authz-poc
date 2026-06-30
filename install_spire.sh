#!/bin/bash
# SPIRE Installation Script for macOS
# Will try multiple versions until one works

cd /Users/bhavnabhatnagar/fun-zone

echo "🔧 Installing SPIRE on macOS..."
echo ""

# Detect architecture
ARCH=$(uname -m)
if [ "$ARCH" = "arm64" ]; then
    echo "Detected: Apple Silicon (M1/M2/M3)"
    SPIRE_ARCH="darwin-arm64"
else
    echo "Detected: Intel Mac"
    SPIRE_ARCH="darwin-amd64"
fi

# Try multiple versions (from newest to oldest stable releases)
VERSIONS=("1.11.0" "1.15.1" "1.10.3" "1.10.0" "1.9.6" "1.9.5" "1.9.4" "1.9.0" "1.8.10")

echo ""
echo "Will try downloading these versions: ${VERSIONS[*]}"
echo ""

SUCCESS=0
for VERSION in "${VERSIONS[@]}"; do
    DOWNLOAD_URL="https://github.com/spiffe/spire/releases/download/v${VERSION}/spire-${VERSION}-${SPIRE_ARCH}.tar.gz"
    
    echo "Trying v${VERSION}..."
    echo "URL: ${DOWNLOAD_URL}"
    
    if curl -L -f -o spire.tar.gz "${DOWNLOAD_URL}" 2>/dev/null; then
        # Check if download is valid (not an error page)
        FILE_SIZE=$(stat -f%z spire.tar.gz 2>/dev/null || echo "0")
        if [ "$FILE_SIZE" -gt 100000 ]; then
            echo "✅ Successfully downloaded v${VERSION} (${FILE_SIZE} bytes)"
            SPIRE_VERSION="${VERSION}"
            SUCCESS=1
            break
        else
            echo "   ❌ File too small, trying next version..."
            rm -f spire.tar.gz
        fi
    else
        echo "   ❌ Version not found, trying next..."
    fi
    echo ""
done

if [ "$SUCCESS" -eq 0 ]; then
    echo ""
    echo "❌ All automatic downloads failed."
    echo ""
    echo "Please download manually:"
    echo "1. Go to: https://github.com/spiffe/spire/releases"
    echo "2. Find the latest release"
    echo "3. Download: spire-*-${SPIRE_ARCH}.tar.gz"
    echo "4. Move it to: /Users/bhavnabhatnagar/fun-zone/spire.tar.gz"
    echo "5. Run this script again or manually run: tar xzf spire.tar.gz"
    exit 1
fi

echo ""

echo "Extracting..."

tar xzf spire.tar.gz

# Find the extracted directory
SPIRE_DIR=$(ls -d spire-*/ | head -1)
SPIRE_DIR=${SPIRE_DIR%/}  # Remove trailing slash

if [ ! -d "$SPIRE_DIR" ]; then
    echo "❌ Extraction failed - directory not found"
    exit 1
fi

echo "✅ Extracted to: ${SPIRE_DIR}"
echo ""
echo "Verifying binaries..."

if [ -f "${SPIRE_DIR}/bin/spire-server" ] && [ -f "${SPIRE_DIR}/bin/spire-agent" ]; then
    echo "✅ SPIRE binaries found"
    echo ""
    
    # Make binaries executable
    chmod +x ${SPIRE_DIR}/bin/*
    
    # Show versions
    echo "Installed versions:"
    ${SPIRE_DIR}/bin/spire-server --version
    ${SPIRE_DIR}/bin/spire-agent --version
    
    echo ""
    echo "🎉 SPIRE installation complete!"
    echo ""
    echo "Next steps:"
    echo "1. Start SPIRE server:"
    echo "   cd ${SPIRE_DIR}"
    echo "   ./bin/spire-server run -config conf/server/server.conf &"
    echo ""
    echo "2. Start SPIRE agent (in another terminal):"
    echo "   cd ${SPIRE_DIR}"
    echo "   ./bin/spire-agent run -config conf/agent/agent.conf &"
    echo ""
    echo "3. Register a workload:"
    echo "   ./bin/spire-server entry create \\"
    echo "     -spiffeID spiffe://example.org/workload/backend \\"
    echo "     -parentID spiffe://example.org/spire/agent/x509pop/\$(hostname) \\"
    echo "     -selector unix:uid:\$(id -u)"
    echo ""
    echo "4. Set socket path:"
    echo "   export SPIFFE_ENDPOINT_SOCKET=unix:///tmp/spire-agent/public/api.sock"
    echo ""
else
    echo "❌ SPIRE binaries not found in ${SPIRE_DIR}/bin/"
    ls -la ${SPIRE_DIR}/bin/ || true
    exit 1
fi
