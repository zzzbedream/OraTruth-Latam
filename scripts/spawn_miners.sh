#!/bin/bash

# ============================================
# Dummy Miner Fleet — 5 Extra Miners for Realistic Metagraph
# ============================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m'

NETUID="${1}"
NETWORK="${2:-test}"

if [ -z "$NETUID" ]; then
    echo -e "${RED}❌ Usage: ./scripts/spawn_miners.sh <NETUID> [network]${NC}"
    exit 1
fi

echo -e "${MAGENTA}"
echo "╔═══════════════════════════════════════════════════╗"
echo "║   ⛏️  Dummy Miner Fleet — 5 Extra Miners         ║"
echo "║   NetUID: ${NETUID} | Network: ${NETWORK}        ║"
echo "╚═══════════════════════════════════════════════════╝"
echo -e "${NC}\n"

MINERS=(
    "miner_accurate_1:accurate"
    "miner_accurate_2:accurate"
    "miner_noisy_1:noisy"
    "miner_noisy_2:noisy"
    "miner_dead_1:dead"
)

echo -e "${CYAN}━━━ Step 1: Creating Wallets ━━━${NC}\n"
for entry in "${MINERS[@]}"; do
    name="${entry%%:*}"
    echo -e "${YELLOW}Creating wallet: $name${NC}"
    btcli wallet new_coldkey --wallet.name "$name" --n-words 12 --no-password 2>/dev/null || true
    btcli wallet new_hotkey --wallet.name "$name" --wallet.hotkey default 2>/dev/null || true
    echo -e "${GREEN}✅ $name${NC}"
done

echo -e "\n${CYAN}━━━ Step 2: Funding ━━━${NC}\n"
for entry in "${MINERS[@]}"; do
    name="${entry%%:*}"
    echo -e "${YELLOW}⛽ Funding $name...${NC}"
    btcli wallet faucet --wallet.name "$name" --subtensor.network "$NETWORK" 2>&1 || true
done

echo -e "\n${CYAN}━━━ Step 3: Registering ━━━${NC}\n"
for entry in "${MINERS[@]}"; do
    name="${entry%%:*}"
    echo -e "${YELLOW}📝 Registering $name...${NC}"
    btcli subnet register --netuid "$NETUID" --wallet.name "$name" --wallet.hotkey default --subtensor.network "$NETWORK" 2>&1 || true
    echo -e "${GREEN}✅ $name${NC}\n"
done

echo -e "\n${CYAN}━━━ Step 4: Launching ━━━${NC}\n"
PIDS=()
PORT=8092
for entry in "${MINERS[@]}"; do
    name="${entry%%:*}"
    mode="${entry##*:}"
    [ "$mode" = "dead" ] && { echo -e "${YELLOW}💀 $name (dead)${NC}"; continue; }
    
    NOISE="0.05"
    [ "$mode" = "noisy" ] && NOISE="0.5"
    
    echo -e "${CYAN}⛏️  Starting $name (mode:$mode port:$PORT)${NC}"
    python neurons/miner.py --netuid "$NETUID" --subtensor.network "$NETWORK" \
        --wallet.name "$name" --wallet.hotkey default --mode dummy \
        --noise-level "$NOISE" --axon.port "$PORT" &
    PIDS+=($!)
    PORT=$((PORT + 1))
    sleep 2
done

echo -e "\n${GREEN}"
echo "╔═══════════════════════════════════════════════════╗"
echo "║   ✅ Fleet Deployed!                             ║"
echo "║   2 Accurate → High Emission                    ║"
echo "║   2 Noisy → Low/Zero Emission                   ║"
echo "║   1 Dead → Zero (inactive)                      ║"
echo "╚═══════════════════════════════════════════════════╝"
echo -e "${NC}"
echo -e "PIDs: ${PIDS[*]}"
echo -e "Stop: kill ${PIDS[*]}"
