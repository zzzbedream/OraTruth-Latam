#!/bin/bash

# ============================================
# Auto Faucet Script - LatAm Truth Oracle
# Loops until owner wallet reaches 1500+ TAO
# ============================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m'
BOLD='\033[1m'

TARGET_TAO=1500
RETRY_DELAY=5
WALLET_NAME="${1:-owner}"
NETWORK="${2:-test}"

echo -e "${MAGENTA}${BOLD}"
echo "╔═══════════════════════════════════════════════════╗"
echo "║   ⛽ Auto Faucet - LatAm Truth Oracle             ║"
echo "║   Target: ${TARGET_TAO} TAO | Wallet: ${WALLET_NAME}              ║"
echo "╚═══════════════════════════════════════════════════╝"
echo -e "${NC}\n"

ATTEMPT=0
SUCCESS=0

get_balance() {
    local bal=$(btcli wallet balance --wallet.name "$WALLET_NAME" --subtensor.network "$NETWORK" 2>/dev/null \
        | grep -oP '[\d]+\.[\d]+' | head -1)
    echo "${bal:-0}"
}

check_target() {
    local current_balance=$(get_balance)
    echo -e "${CYAN}💰 Current balance: ${BOLD}${current_balance} TAO${NC}"
    local reached=$(echo "$current_balance >= $TARGET_TAO" | bc -l 2>/dev/null || \
                    awk "BEGIN {print ($current_balance >= $TARGET_TAO)}")
    if [ "$reached" = "1" ]; then
        echo -e "\n${GREEN}${BOLD}"
        echo "╔═══════════════════════════════════════════════════╗"
        echo "║   🎉 TARGET REACHED: ${current_balance} TAO!     ║"
        echo "║   Attempts: ${ATTEMPT} | Successes: ${SUCCESS}   ║"
        echo "╚═══════════════════════════════════════════════════╝"
        echo -e "${NC}"
        return 0
    fi
    return 1
}

echo -e "${YELLOW}📊 Checking initial balance...${NC}"
if check_target; then
    echo -e "${GREEN}✅ Already have enough TAO!${NC}"
    exit 0
fi

echo -e "\n${YELLOW}⛏️  Starting faucet loop (Ctrl+C to stop)...${NC}\n"

while true; do
    ATTEMPT=$((ATTEMPT + 1))
    echo -e "${CYAN}━━━ Attempt #${ATTEMPT} | Successes: ${SUCCESS} ━━━${NC}"
    
    if btcli wallet faucet --wallet.name "$WALLET_NAME" --subtensor.network "$NETWORK" 2>&1; then
        SUCCESS=$((SUCCESS + 1))
        echo -e "${GREEN}✅ Faucet #${ATTEMPT} SUCCEEDED (Total: ${SUCCESS})${NC}\n"
    else
        echo -e "${RED}❌ Faucet #${ATTEMPT} FAILED${NC}"
        echo -e "${YELLOW}⏳ Waiting ${RETRY_DELAY}s...${NC}\n"
        sleep $RETRY_DELAY
        continue
    fi
    
    if check_target; then
        echo -e "${GREEN}🚀 Ready! Run: ./scripts/deploy_testnet.sh${NC}"
        exit 0
    fi
    
    sleep $RETRY_DELAY
done
