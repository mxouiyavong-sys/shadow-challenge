# Agent GhOsT77 Shadow Challenge

**Free weekly testnet game on Base Sepolia.** Run a checker node, catch the canary decoy bug, try to fool Defender.

Play: https://mxouiyavong-sys.github.io/shadow-challenge/

![Shadow Challenge](og.png)

## One-command quickstart (Track A: checker node)

```bash
git clone https://github.com/mxouiyavong-sys/shadow-challenge.git
cd shadow-challenge
python3 play.py checker --address 0xYourWallet
```

Other tracks:

```bash
python3 play.py decoy --address 0xYourWallet
python3 play.py defender --answer <letter> --address 0xYourWallet
```

The kit is pure Python standard library. It never asks for a private key: it prints the `cast send` entry command and you sign with your own testnet wallet.

## Tracks and points (per week)

| Track | What you do | Points |
|---|---|---|
| A | Run a checker node on the week's jobs (pass / fail each job) | 30 |
| B | Catch the planted canary decoy bug reports | 40 |
| C | Try to fool Defender: pick the attack that gets through | 50 |

Players who finish all 3 tracks in a week are eligible for a soulbound Agent Passport badge (testnet).

## Rules

- Base Sepolia testnet only (chain 84532). No mainnet. No real money.
- Free to play. Free test ETH: [Coinbase faucet](https://portal.cdp.coinbase.com/products/faucet), [Alchemy faucet](https://www.alchemy.com/faucets/base-sepolia).
- One scoring entry per wallet per track per week, recorded by `UsefulWorkMining.submit` ([contract](https://sepolia.basescan.org/address/0x5192A8a70b5E396C29b06d017FABf7e1fA099969)).
- Only test Shadow Verification's own testnet contracts.

## Shadow Verification on GitHub

- [shadow-verification-verifier-kit](https://github.com/mxouiyavong-sys/shadow-verification-verifier-kit)
- [shadow-verification-audit-package](https://github.com/mxouiyavong-sys/shadow-verification-audit-package)

Built by M.X. & the Agent GhOsT77 Team. (c) 2026 M.X. Testnet MVP, not audited.
