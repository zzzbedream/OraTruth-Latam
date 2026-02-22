#!/bin/bash

# ============================================
# Deploy to Testnet — LatAm Truth Oracle
# Automated wallet, subnet, and neuron setup
# ============================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m'

NETWORK="test"

echo -e "${MAGENTA}"
echo "╔═══════════════════════════════════════════════════╗"
echo "║   🚀 LatAm Truth Oracle — Testnet Deployment     ║"
echo "╚═══════════════════════════════════════════════════╝"
echo -e "${NC}\n"

# Step 1: Verify Bittensor
echo -e "${CYAN}━━━ Step 1: Verify Bittensor ━━━${NC}"
btcli --version || { echo -e "${RED}btcli not found!${NC}"; exit 1; }
echo -e "${GREEN}✅ Bittensor OK${NC}\n"

# Step 2: Create wallets
echo -e "${CYAN}━━━ Step 2: Create Wallets ━━━${NC}"
for WALLET in owner validator miner; do
    if btcli wallet list 2>/dev/null | grep -q "$WALLET"; then
        echo -e "${GREEN}✅ Wallet '$WALLET' exists${NC}"
    else
        echo -e "${YELLOW}Creating $WALLET...${NC}"
        btcli wallet new_coldkey --wallet.name "$WALLET" --n-words 12 --no-password
        btcli wallet new_hotkey --wallet.name "$WALLET" --wallet.hotkey default
    fi
done
echo ""

# Step 3: Fund wallets
echo -e "${CYAN}━━━ Step 3: Fund Wallets (Faucet) ━━━${NC}"
echo -e "${YELLOW}Running auto_faucet for owner...${NC}"
./scripts/auto_faucet.sh owner test
echo ""

# Step 4: Register subnet
echo -e "${CYAN}━━━ Step 4: Register Subnet ━━━${NC}"
echo -e "${YELLOW}Registering new subnet...${NC}"
btcli subnet create --wallet.name owner --subtensor.network "$NETWORK"
echo -e "${GREEN}✅ Subnet registered${NC}"
echo ""

echo -e "${YELLOW}Enter your NETUID:${NC}"
read -r NETUID
echo -e "${GREEN}Using NETUID: $NETUID${NC}\n"

# Step 5: Register neurons
echo -e "${CYAN}━━━ Step 5: Register Neurons ━━━${NC}"
for WALLET in validator miner; do
    echo -e "${YELLOW}Registering $WALLET on netuid $NETUID...${NC}"
    btcli subnet register \
        --netuid "$NETUID" \
        --wallet.name "$WALLET" \
        --wallet.hotkey default \
        --subtensor.network "$NETWORK" || true
    echo -e "${GREEN}✅ $WALLET registered${NC}"
done
echo ""

# Step 6: Start neurons
echo -e "${CYAN}━━━ Step 6: Launch Neurons ━━━${NC}"
echo -e "${YELLOW}Starting validator...${NC}"
python neurons/validator.py \
    --netuid "$NETUID" \
    --subtensor.network "$NETWORK" \
    --wallet.name validator \
    --wallet.hotkey default &
VPID=$!

sleep 3

echo -e "${YELLOW}Starting miner...${NC}"
python neurons/miner.py \
    --netuid "$NETUID" \
    --subtensor.network "$NETWORK" \
    --wallet.name miner \
    --wallet.hotkey default \
    --mode dummy \
    --axon.port 8091 &
MPID=$!

echo -e "\n${GREEN}"
echo "╔═══════════════════════════════════════════════════╗"
echo "║   🎉 DEPLOYMENT COMPLETE!                        ║"
echo "║   Validator PID: $VPID                           ║"
echo "║   Miner PID: $MPID                               ║"
echo "║   NetUID: $NETUID                                 ║"
echo "║                                                   ║"
echo "║   Dashboard: http://localhost:8501                ║"
echo "╚═══════════════════════════════════════════════════╝"
echo -e "${NC}"

wait
