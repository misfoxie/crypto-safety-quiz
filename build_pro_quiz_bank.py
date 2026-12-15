import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "output")

with open(os.path.join(OUT_DIR, "loss_reasons_taxonomy.json"), encoding="utf-8") as f:
    taxonomy = {item["id"]: item for item in json.load(f)}


def q(qid, cat, title, prompt, opts, takeaway):
    """Helper to build a clean Pro quiz item.
    opts: list of tuples (text, is_correct, conseq_title, what_happens, loss_pct)
    """
    letters = ["A", "B", "C", "D"]
    formatted_opts = []
    for i, (text, is_correct, c_title, what_happens, loss_pct) in enumerate(opts):
        formatted_opts.append({
            "id": letters[i],
            "text": text,
            "is_correct": is_correct,
            "consequence_title": c_title,
            "what_happens_to_you": what_happens,
            "simulated_loss_percent": loss_pct
        })
    return {
        "id": qid,
        "reason_category": cat,
        "difficulty": "pro",
        "scenario_title": title,
        "scenario_prompt": prompt,
        "options": formatted_opts,
        "lesson_takeaway": takeaway
    }


PRO_SCENARIOS = [
    # --- 1. Advanced Signatures & Permit / Drainer Exploits (P01-P05) ---
    q(
        "P01", "fake_airdrop_drainer",
        "Permit2 `PermitBatch` Off-Chain Signature",
        "You connect to a new DEX aggregator and it prompts an EIP-712 signature for Uniswap's official `Permit2` contract containing `PermitBatch` with 4 tokens (`USDC`, `WETH`, `WBTC`, `stETH`) and an unknown `spender` address with `expiration` set to year 2099. What do you do?",
        [
            ("Sign it, the verifying contract is Uniswap's official Permit2 address, so it must be legitimate.", False,
             "Batch-Drained via Legitimate Permit2!",
             "Drainers intentionally abuse Uniswap's real Permit2 contract! Because you already approved Permit2 once in the past, signing a `PermitBatch` with an attacker's `spender` lets them sweep all 4 tokens in a single atomic transaction.", 100),
            ("Reject immediately, always inspect the `spender` address, token list, and deadline inside Permit2 messages.", True,
             "Safe! You Caught a Permit2 Spender Hijack",
             "Even when the verifying contract is real Permit2, the `spender` field decides who gets your tokens. Checking `spender` saved all 4 assets.", 0),
            ("Sign it, then revoke Permit2 tomorrow if anything looks weird.", False,
             "Swept in the Next 12-Second Block",
             "Automated drainers submit your signed Permit2 message on-chain within seconds. By the time you try to revoke, your balance is already zero.", 100)
        ],
        "In Permit2 signatures, the `verifyingContract` is always Uniswap's real contract, the real danger is a malicious `spender` field."
    ),
    q(
        "P02", "fake_airdrop_drainer",
        "Seaport Zero-Consideration NFT Listing Signature",
        "A collector on X offers to buy your rare NFT OTC via a custom marketplace link. Clicking 'Accept Offer' opens an EIP-712 `OrderComponents` signature for Seaport where `offer` lists your NFT and `consideration` is empty (or sends 0.0001 ETH to an unknown address). What happens if you sign?",
        [
            ("Sign it. Seaport is OpenSea's audited contract, so the buyer's ETH is locked in escrow.", False,
             "You Just Listed Your NFT for Free!",
             "Seaport executes whatever `offer` and `consideration` you sign. Signing an order with empty/tiny consideration lets the attacker immediately call `fulfillOrder` and take your NFT for virtually zero ETH.", 100),
            ("Reject it, only trade on verified marketplaces and verify that `consideration` pays the agreed amount to YOUR address.", True,
             "Safe! You Spotted a Spoofed Seaport Order",
             "Verifying the `consideration` recipient and amount inside EIP-712 marketplace orders completely defeats Seaport/Blur drainer signatures.", 0)
        ],
        "Never sign Seaport/Blur `OrderComponents` without confirming `consideration` pays the exact agreed price to your own wallet."
    ),
    q(
        "P03", "fake_airdrop_drainer",
        "Legacy `eth_sign` Raw 32-Byte Hash Request",
        "A brand-new yield protocol asks you to prove wallet ownership using a legacy `eth_sign` popup showing a raw 32-byte hex hash (`0x9b4f...c812`) with a red wallet warning. You've seen sign-in popups before. What do you do?",
        [
            ("Click Sign, it's just a login challenge like Sign-In With Ethereum (SIWE).", False,
             "You Blind-Signed an Arbitrary Transaction Hash!",
             "`eth_sign` signs ANY raw 32-byte hash without a safety prefix, meaning the attacker can hand you the exact hash of a raw Ethereum transaction transferring all your ETH and submit it directly to the network.", 100),
            ("Reject immediately, real logins use `personal_sign` or EIP-712 (`signTypedData`), NEVER raw `eth_sign`.", True,
             "Safe! You Blocked an `eth_sign` Exploit",
             "Modern dApps never need legacy `eth_sign`. Refusing raw hash signatures prevents blind transaction signing.", 0)
        ],
        "Never approve raw `eth_sign` requests. Legitimate authentication always uses `personal_sign` or readable EIP-712 typed data."
    ),
    q(
        "P04", "smart_contract_exploit",
        "Unlimited ERC-20 Approval to an Upgradeable Proxy",
        "You're swapping $500 USDC on a small new DEX aggregator. The wallet asks for an `Unlimited (2^256 - 1)` USDC approval to an unverified upgradeable proxy contract owned by a 1-of-1 EOA. What's the pro move?",
        [
            ("Approve unlimited so you save $0.50 in gas on future swaps.", False,
             "Proxy Upgraded Later → Entire USDC Balance Swept!",
             "Months later, either the dev rugs or their admin key gets compromised. They upgrade the proxy to call `transferFrom` on every wallet with an old unlimited approval, draining your entire USDC balance even while you're offline.", 100),
            ("Edit the spending cap to exact $500 (or use a battle-tested immutable router) and revoke after use.", True,
             "Safe! Exact Approval Limits Your Blast Radius",
             "Limiting approvals to exact amounts prevents dormant approvals from becoming ticking time bombs if a contract is later upgraded or exploited.", 0)
        ],
        "Never grant unlimited ERC-20 approvals to mutable/upgradeable contracts, set exact spending caps and revoke unused allowances."
    ),
    q(
        "P05", "fake_airdrop_drainer",
        "EIP-7702 Account Delegation to Unknown Contract",
        "A 'gasless claim' site prompts your wallet to sign an EIP-7702 authorization delegating your EOA's code to an unverified smart contract address `0xBad...999`. What happens if you approve?",
        [
            ("Approve it. EIP-7702 is an official Ethereum upgrade for better UX.", False,
             "Your EOA Is Permanently Hijacked by a Malicious Delegate!",
             "Delegating your EOA via EIP-7702 to a malicious contract gives that contract full execution control over your address, allowing it to drain existing and future assets until you explicitly overwrite the delegation.", 100),
            ("Reject immediately, only delegate EIP-7702 to audited, wallet-native smart account implementations.", True,
             "Safe! You Protected Your EOA Delegation",
             "Never delegate your EOA to arbitrary third-party contracts from websites.", 0)
        ],
        "EIP-7702 delegation grants contract-level control over your EOA, never sign delegations to unverified third-party addresses."
    ),

    # --- 2. Wallet, Hardware & OpSec Traps (P06-P10) ---
    q(
        "P06", "frontend_dns_hijack",
        "Hardware Wallet Blind-Signing a Safe Multisig Transfer",
        "You are a signer on a Gnosis Safe treasury. The Safe web UI displays a routine transfer to your own hot wallet, but your hardware wallet screen shows a different `to` address and `delegatecall` operation (`operation: 1`). What do you do?",
        [
            ("Sign it. Safe's web UI is displaying the right recipient, so the hardware screen is just showing internal Safe routing.", False,
             "Compromised Frontend Drained the Entire Treasury!",
             "This is the exact mechanism behind the $1.4B Bybit Safe UI hack: attackers compromised the frontend JS to show a fake routine transfer while feeding a malicious `delegatecall` (`upgradeTo`) payload to the hardware signers. Blind-signing swaps the Safe's master copy and drains everything.", 100),
            ("STOP immediately, never trust a web UI when your hardware wallet screen shows a mismatched address or `delegatecall`.", True,
             "Safe! You Stopped a Bybit-Style UI Spoof",
             "Your hardware wallet screen is the ONLY source of truth. Always verify `to`, `operation` (0 = call, 1 = delegatecall), and `safeTxHash` independently.", 0)
        ],
        "A compromised frontend can lie about what a transaction does. Always verify `to`, `operation`, and hashes on your hardware wallet screen."
    ),
    q(
        "P07", "private_key_seed_leak",
        "Pre-Printed Seed Card Inside a 'Sealed' Hardware Wallet",
        "You bought a discounted hardware wallet from a third-party marketplace seller. The box looks shrink-wrapped, and inside is a professional scratch-off card already containing a 24-word recovery phrase with instructions: 'Enter these words to activate.' What do you do?",
        [
            ("Use the pre-printed phrase, it saves time and came sealed in the box.", False,
             "The Seller Already Owns Your Seed Phrase!",
             "Supply-chain attackers shrink-wrap devices with pre-generated seed cards. The moment you deposit a meaningful amount onto that wallet, the attacker imports the same 24 words and sweeps everything.", 100),
            ("Never use it, return/discard the device; genuine hardware wallets ALWAYS generate a brand-new random seed on-device during setup.", True,
             "Safe! You Caught a Supply-Chain Tampering Attack",
             "Only buy hardware wallets directly from the official manufacturer, verify device attestation, and ONLY use a seed generated fresh on the device screen.", 0)
        ],
        "A real hardware wallet NEVER arrives with a pre-filled seed phrase. Always generate a fresh seed on-device."
    ),
    q(
        "P08", "malware_infostealer",
        "Malicious VS Code Extension Reading Your `.env` File",
        "You're building a Web3 bot in VS Code and install a popular-looking Solidity/Prettier clone extension with 50k downloads (typosquatted publisher name). Your project folder has a `.env` file containing a mainnet deployer private key with 12 ETH. What's the risk?",
        [
            ("No risk. VS Code extensions only syntax-highlight code and can't read `.env` files.", False,
             "Deployer Key Exfiltrated & 12 ETH Swept in Seconds!",
             "VS Code extensions run with full Node.js filesystem and network access. Malicious typosquatted extensions silently scan workspaces for `.env` files, `PRIVATE_KEY`, and MetaMask vaults and exfiltrate them to attacker servers.", 100),
            ("Never store mainnet private keys in plaintext `.env` files, use hardware signers/encrypted keystores and verify extension publishers.", True,
             "Safe! Strong Dev OpSec",
             "Using encrypted keystores (e.g. `cast wallet import`) or hardware wallets for mainnet deployments prevents `.env` leaks from costing you ETH.", 0)
        ],
        "Never store mainnet private keys in plaintext `.env` files, extensions, npm scripts, and git accidents exfiltrate them constantly."
    ),
    q(
        "P09", "impersonation_social_engineering",
        "SMS 2FA + Email Recovery Chain on Your Exchange",
        "Your main exchange account has a strong unique password, SMS 2FA enabled, and is linked to your everyday Gmail account (which also uses SMS recovery). Why is this still vulnerable for a high-value account?",
        [
            ("It's completely safe, nobody can guess a 20-character password plus an SMS code.", False,
             "SIM-Swap Hijacks Both Your Email and Exchange!",
             "An attacker bribes or socially engineers your mobile carrier to port your number (SIM swap). They intercept your SMS codes, reset your Gmail password, reset your exchange password, and drain your account in minutes.", 100),
            ("Remove SMS 2FA completely, switch to hardware security keys (YubiKey/Passkeys) or an offline TOTP app + withdrawal address whitelisting.", True,
             "Safe! SIM-Swap Proof Account",
             "Eliminating SMS from both your email and exchange (plus enabling 24-hour withdrawal whitelisting) stops SIM-swap account takeovers.", 0)
        ],
        "SMS 2FA is vulnerable to SIM-swapping. Always use hardware passkeys/YubiKeys or an authenticator app + withdrawal whitelisting."
    ),
    q(
        "P10", "private_key_seed_leak",
        "Generating All 3 Keys of a 2-of-3 Multisig on One Laptop",
        "To upgrade security, you create a 2-of-3 Safe multisig, and generate all 3 signer wallets on the same daily-driver laptop so it's easy to manage. What's wrong with this setup?",
        [
            ("Nothing, 2-of-3 multisig is always safer than a single wallet regardless of where keys live.", False,
             "Single Point of Compromise Defeats the Entire Multisig!",
             "If your daily laptop gets hit by an infostealer, the attacker steals ALL 3 keys at once and signs the 2-of-3 threshold themselves. A multisig only adds real security when signers live on separate hardware devices/environments.", 100),
            ("Put each signer on a separate independent hardware wallet (ideally different vendors/locations) so one compromised machine can't reach threshold.", True,
             "Safe! True Defense-in-Depth Multisig",
             "Separating multisig signers across distinct hardware devices ensures no single malware infection or lost device can drain your treasury.", 0)
        ],
        "A multisig with all keys on one computer is just a complicated single-point-of-failure. Isolate signers on separate hardware devices."
    ),

    # --- 3. Smart Contract & DeFi Protocol Risks (P11-P15) ---
    q(
        "P11", "rug_pull_exit_scam",
        "0-Second Timelock on an Upgradeable Lending Pool",
        "You're reviewing a new lending protocol with $40M TVL before depositing $25k. On Etherscan, you see the Pool is a UUPS proxy whose `owner` is a 2-of-3 multisig with a **0-second timelock**. What does this mean for your deposit?",
        [
            ("It's safe because a 2-of-3 multisig can't be rug-pulled.", False,
             "Instant Malicious Upgrade Drains All Deposits With Zero Warning!",
             "With a 0-second timelock, if 2 signers collude or get phished, they can upgrade the contract and drain all $40M in a single block, giving depositors zero window to exit.", 100),
            ("Treat 0-second upgradeability as high custody risk, prefer immutable contracts or proxies behind a 48h+ timelock with public monitoring.", True,
             "Safe! You Audited the Governance Risk",
             "A meaningful timelock (24-72h+) lets users and monitoring bots detect malicious upgrades and withdraw before they activate.", 0)
        ],
        "Always check proxy admin ownership and timelock duration on Etherscan before depositing large capital into DeFi."
    ),
    q(
        "P12", "smart_contract_exploit",
        "ERC-4626 Empty Vault First-Depositor Inflation Attack",
        "A brand-new yield vault (ERC-4626) just deployed with $0 TVL. You notice someone deposited 1 wei to mint 1 share, then directly transferred 50,000 USDC into the vault contract via `transfer()` (not `deposit()`). You're about to deposit $10,000 USDC. What happens?",
        [
            ("Great! You'll get a share of the free 50,000 USDC sitting in the vault!", False,
             "Your $10,000 Rounds Down to 0 Vault Shares!",
             "In an unprotected ERC-4626 vault, inflating share price to 50,000 USDC per 1 wei share causes your $10,000 deposit to round down to `0` shares (`10000 / 50000 = 0`). The attacker immediately redeems their 1 share and steals your entire $10,000!", 100),
            ("Do NOT deposit, this is a textbook ERC-4626 inflation attack; only use vaults with dead shares / virtual offset protection.", True,
             "Safe! You Spotted a Vault Inflation Trap",
             "Never be the second depositor into an unseeded, unprotected ERC-4626 vault where totalSupply is tiny compared to underlying assets.", 0)
        ],
        "Watch out for ERC-4626 first-depositor inflation attacks on newly deployed vaults without virtual shares or burned initial liquidity."
    ),
    q(
        "P13", "smart_contract_exploit",
        "Read-Only Reentrancy on an Integrated LP Oracle",
        "A small lending fork lets you borrow ETH using Curve/Balancer LP tokens as collateral, pricing the LP token by calling `get_virtual_price()` directly without checking the pool's reentrancy lock. Why is this dangerous for ETH lenders in that pool?",
        [
            ("It's fine - `get_virtual_price()` is a `view` function, so it can't be exploited by reentrancy.", False,
             "Read-Only Reentrancy Inflates LP Price & Drains Your ETH!",
             "During `remove_liquidity`, the LP pool sends ETH before updating internal balances. In that callback window, `get_virtual_price()` returns a temporarily inflated value, letting an attacker borrow and drain all ETH from the lending pool.", 100),
            ("Avoid lending protocols that read raw AMM `view` prices without reentrancy guards or Chainlink/TWAP verification.", True,
             "Safe! You Caught a Read-Only Reentrancy Vector",
             "Even `view` functions can return stale/manipulated state mid-callback. Protocols must check pool locks or use manipulation-resistant oracles.", 0)
        ],
        "Read-only reentrancy exploits stale `view` function outputs mid-transaction to drain integrated lending protocols."
    ),
    q(
        "P14", "governance_market_manipulation",
        "DAO Treasury With Low Quorum & No Flash-Loan Snapshot",
        "A DeFi protocol holds $15M in its DAO treasury, and its governance token trades with only $300k liquidity on DEXs. Proposals use current token balance (no prior block snapshot) and pass with 5% quorum. What's the risk?",
        [
            ("Safe, the DAO is decentralized and governed by token holders.", False,
             "Flash-Loan Governance Takeover Drains the $15M Treasury!",
             "An attacker borrows governance tokens via a flash loan (or buys 5% cheaply), submits and passes a malicious proposal in one transaction, and drains the entire $15M treasury (like the Beanstalk $182M exploit).", 100),
            ("Avoid protocols whose governance lacks block-number snapshots, sufficient quorum, and multi-day execution timelocks.", True,
             "Safe! You Checked Governance Economics",
             "When acquiring quorum costs less than the treasury value, or can be flash-loaned, the treasury is a sitting duck.", 0)
        ],
        "Always compare the cost of acquiring DAO quorum against the protocol's TVL/treasury, and check for snapshot + timelock protections."
    ),
    q(
        "P15", "oracle_price_manipulation",
        "Single-Block Spot Price Oracle in a Lending Market",
        "A lending protocol prices a low-cap collateral token by querying `UniswapV2Pair.getReserves()` directly on-chain (spot price, no TWAP or Chainlink). You supply $10,000 USDC to earn 18% APY. What's the risk?",
        [
            ("Safe. Uniswap reserves reflect the real market price.", False,
             "1-Block Flash Loan Pumps Spot Price & Leaves You With Bad Debt!",
             "An attacker uses a flash loan to swap on Uniswap, momentarily spiking `getReserves()` price 10x within the same block, borrows all real USDC from your lending pool, swaps back, and repays the flash loan, leaving lenders with worthless collateral.", 100),
            ("Never lend into pools using raw spot `getReserves()` oracles, require decentralized oracles (Chainlink/Pyth) or long-window TWAPs.", True,
             "Safe! You Avoided a Classic Spot-Oracle Drain",
             "Over 165 oracle/price-manipulation hacks ($900M+ in our dataset) exploited spot prices like `getReserves()`.", 0)
        ],
        "Raw DEX spot prices (`getReserves()`) can be manipulated within a single block via flash loans. Always verify oracle architecture."
    ),

    # --- 4. MEV, DEX & Slippage Traps (P16-P20) ---
    q(
        "P16", "governance_market_manipulation",
        "15% Slippage Tolerance on a $25,000 Public-Mempool Swap",
        "Your swap on an illiquid token keeps failing due to volatility, so you crank slippage tolerance up to 15% and broadcast a $25,000 swap straight to the public Ethereum mempool. What happens?",
        [
            ("You'll probably get the market price anyway, 15% is just a safety buffer.", False,
             "MEV Sandwich Bot Extracts Nearly the Full 15% (~$3,500)!",
             "Jaredfromsubway-style MEV searchers spot your 15% slippage in the public mempool, front-run your swap to push the price up by 14.9%, let your transaction execute at the worst possible price, and immediately back-run sell, pocketing ~$3,500 risk-free.", 100),
            ("Keep slippage tight (0.3%-1%) and route through MEV-protected RPCs (Flashbots Protect / MEV Blocker / CoW Swap).", True,
             "Safe! You Defeated MEV Sandwiching",
             "Private orderflow RPCs and tight slippage tolerances prevent sandwich bots from seeing and exploiting your swap.", 0)
        ],
        "High slippage in the public mempool is an open invitation for MEV sandwich bots. Use tight slippage and MEV-protected RPCs."
    ),
    q(
        "P17", "malware_infostealer",
        "YouTube 'Passive Income MEV Arbitrage Bot' Remix Tutorial",
        "A slick YouTube video with positive comments shows a Solidity 'Uniswap Frontrun/MEV Bot' you deploy in Remix IDE and fund with 1 ETH to earn 0.2 ETH/day passively. Inside the code is a strange `parseMempool()` helper concatenating hex strings. What is it?",
        [
            ("A legit arbitrage bot, it's open-source Solidity I'm deploying myself in Remix!", False,
             "Hidden Backdoor Sends Your 1 ETH Straight to the Scammer!",
             "The obfuscated `parseMempool()` hex math reconstructs the scammer's wallet address. The instant you click `start()` or `withdraw()`, your own contract transfers 100% of your funded ETH straight to the scammer.", 100),
            ("Never deploy and fund copy-pasted 'free MEV bot' Solidity code from YouTube/TikTok, 100% of them are obfuscated wallet drainers.", True,
             "Safe! You Spotted a Remix MEV Bot Scam",
             "Real MEV bots require specialized off-chain infrastructure and never get given away for free on YouTube.", 0)
        ],
        "Every 'free passive-income MEV/arbitrage bot' Remix tutorial on YouTube is a scam with an obfuscated attacker address inside."
    ),
    q(
        "P18", "frontend_dns_hijack",
        "Custom RPC URL From a Random Airdrop Guide",
        "A guide for a new L2 testnet tells you to add a custom RPC URL (`https://fast-rpc-bonus[.]xyz`) to your wallet so transactions confirm faster. What could a malicious RPC do?",
        [
            ("Nothing bad. RPCs only read blockchain data and broadcast signed transactions.", False,
             "Spoofed Balances, Fake Simulations & Censored Revokes!",
             "A malicious RPC can lie about your token balances, fake transaction simulation previews to hide a drain, front-run your swaps, log your IP/wallet mapping, or drop your emergency `revoke` transactions.", 100),
            ("Only use official chain RPCs or reputable providers (Alchemy, Infura, QuickNode, LlamaRPC, Cloudflare).", True,
             "Safe! Trusted RPC Hygiene",
             "Your RPC is your window into the blockchain, never point your wallet at an untrusted third-party RPC.", 0)
        ],
        "An untrusted RPC can spoof simulation results, track your IP, front-run swaps, or censor emergency transactions."
    ),
    q(
        "P19", "fake_airdrop_drainer",
        "DEX Aggregator `multicall` With Unknown `recipient`",
        "You're inspecting a swap transaction simulation before signing. It calls a real DEX router's `multicall`, doing a legitimate swap, followed by a second call `sweepToken(WETH, 0, 0xAttacker...)`. What happens if you confirm?",
        [
            ("Confirm it, the target contract is the real verified Uniswap Router!", False,
             "Real Router Sweeps Your Swapped Tokens to the Attacker!",
             "Even calling a real verified router is dangerous if the `recipient` or `sweepToken` destination inside `multicall` is set to an attacker's address by a compromised frontend.", 100),
            ("Reject immediately, always verify the final recipient and net balance changes in your wallet simulator.", True,
             "Safe! You Checked the Multicall Recipient",
             "Inspecting net balance changes ('You send X, You receive 0') catches malicious router parameters instantly.", 0)
        ],
        "Even legitimate verified DEX routers can send your output tokens to a hacker if the `recipient` parameter is manipulated."
    ),
    q(
        "P20", "oracle_price_manipulation",
        "Market-Order Selling $100k on a Thin Orderbook / Pool",
        "You want to exit a $100,000 position in a mid-cap token where the main DEX pool only has $180,000 total liquidity. You submit it as a single market swap without checking price impact. What happens?",
        [
            ("You get roughly the CoinGecko price minus a 0.3% swap fee.", False,
             "Massive Price Impact Destroys ~35% of Your Value!",
             "On a constant-product AMM (`x * y = k`), selling $100k into a $180k pool causes brutal price impact (~35%+), and arbitrage bots immediately buy the cheap tokens back, permanently costing you tens of thousands of dollars.", 70),
            ("Check price impact first, split into smaller TWAP orders, use a DEX aggregator (1inch/Paraswap/CoW), or use limit orders.", True,
             "Safe! Smart Execution Saved Tens of Thousands",
             "Always check price impact percentage before confirming swaps on thin pools.", 0)
        ],
        "Always check Price Impact before swapping large sizes, use aggregators, limit orders, or TWAP splitting on thin liquidity."
    ),

    # --- 5. Social Engineering Targeting Pros & Developers (P21-P25) ---
    q(
        "P21", "malware_infostealer",
        "Lazarus-Style Web3 Job Interview `npm install` Repo",
        "A recruiter for a 'stealth Web3 startup' sends a GitHub repo for a quick 15-minute live coding interview and asks you to run `npm install && npm start` on your dev laptop (which has MetaMask and SSH keys). What's the hidden trap?",
        [
            ("Safe. I'll glance at `index.js` first; `npm install` only downloads packages.", False,
             "Trojanized `postinstall` Script & Obfuscated Code Steals Every Wallet!",
             "North Korean (Lazarus) groups run massive fake Web3 recruiting campaigns. Malicious `package.json` `postinstall` hooks or hidden one-liners inside a bundled dependency silently exfiltrate Chrome wallet vaults, Keychain passwords, and `.env` files the moment you run `npm install`.", 100),
            ("Never run untrusted interview repos on a host with crypto/keys, inspect in a disposable cloud container/VM with zero credentials.", True,
             "Safe! You Dodged the #1 Dev-Targeting Crypto Attack",
             "Always isolate untrusted code inside a clean VM or GitHub Codespace with no wallets or secrets.", 0)
        ],
        "Fake Web3 coding tests (`npm install` / Python repos) are a top nation-state attack vector. Never run them on a machine holding keys."
    ),
    q(
        "P22", "malware_infostealer",
        "Telegram 'Safeguard Verification Bot' Asking You to Press Win+R",
        "You click an invite link to a well-known crypto alpha group on Telegram. A 'Safeguard Human Verification' bot pops up saying: 'Press Win+R, Ctrl+V, and Enter to verify your browser session.' What is this?",
        [
            ("A quick anti-bot CAPTCHA check. Telegram bots use Windows verification now.", False,
             "ClickFix Attack Just Installed a PowerShell Infostealer!",
             "The website silently copied a malicious PowerShell command to your clipboard. Pressing `Win+R → Ctrl+V → Enter` executes it directly with your user privileges, stealing browser wallets, Telegram sessions, and passwords in seconds.", 100),
            ("Close immediately. NO real CAPTCHA or Telegram bot EVER asks you to paste commands into Run (`Win+R`) or Terminal.", True,
             "Safe! You Defeated a ClickFix Malware Trap",
             "Never paste clipboard commands into `Win+R`, PowerShell, or macOS Terminal from any website or verification bot.", 0)
        ],
        "Any 'verification' asking you to press `Win+R` or paste into Terminal is a ClickFix infostealer attack."
    ),
    q(
        "P23", "impersonation_social_engineering",
        "Compromised Friend's Telegram Asking to 'Beta Test' a Game",
        "A real crypto friend you've known for 2 years messages you on Telegram: 'Hey bro, my team just launched our Web3 game beta, can you download this `.exe`/`.dmg` build and give me 2 mins of feedback?' What do you do?",
        [
            ("Download and run it. I know this guy personally and we've chatted in this exact thread before!", False,
             "Your Friend's Telegram Was Hacked. You Just Installed a Drainer!",
             "Attackers hijack real Telegram/Discord accounts specifically to message their trusted contacts with trojanized 'beta game' or 'meeting app' installers. Running it compromises your machine and wallets.", 100),
            ("Verify via a separate channel (phone call / Signal / voice note) and NEVER run unsigned binaries on a crypto machine.", True,
             "Safe! Out-of-Band Verification Saved You",
             "Never trust an executable file just because it came from a friend's chat account, compromised accounts are a favorite vector.", 0)
        ],
        "Always verify unexpected downloads or urgent money requests from friends through a second independent channel."
    ),
    q(
        "P24", "malware_infostealer",
        "Trojanized GitHub '0-Day Exploit PoC' Repository",
        "You're a security-curious pro and find a trending GitHub repo claiming to be a PoC for a brand-new CVE or crypto tool. It has 300 stars and a `requirements.txt` + `setup.py`. You run it on your main machine. What's the risk?",
        [
            ("Safe, it has 300 GitHub stars and looks like a normal Python script.", False,
             "Fake-Starred Repo Installed a Backdoor Targeting Crypto Pros!",
             "Attackers buy hundreds of fake GitHub stars and plant hidden payloads inside `setup.py`, base64-encoded strings, or fake dependencies specifically to infect crypto developers and researchers.", 100),
            ("Audit every line and dependency first, and only execute untrusted GitHub repos inside a disposable VM/sandbox.", True,
             "Safe! Zero-Trust Code Execution",
             "GitHub stars are easily botted. Always sandbox unknown repos before running them.", 0)
        ],
        "GitHub stars can be bought. Never run untrusted PoCs or scripts outside an isolated VM/sandbox."
    ),
    q(
        "P25", "impersonation_social_engineering",
        "Urgent Zoom Call With a 'Founder' Requesting Treasury Sign-Off",
        "You join a brief, slightly choppy video call where your DAO's founder urgently asks you to sign a $250k vendor payment on Safe right now because they're boarding a flight, and their audio glitches when you ask a follow-up question. What do you do?",
        [
            ("Sign it quickly. I literally saw their face and heard their voice on Zoom!", False,
             "AI Deepfake Video Call Just Stole $250k!",
             "Attackers use real-time AI voice cloning and deepfake video (plus fake 'bad connection' excuses) to pressure treasury signers into bypassing normal approval workflows.", 100),
            ("Refuse to bypass standard procedure, verify the invoice, wallet address, and approval in your official governance/multisig workflow.", True,
             "Safe! Process Beats Deepfakes Every Time",
             "Strict written multisig procedures and mandatory waiting periods neutralize AI deepfake social engineering.", 0)
        ],
        "Real-time AI deepfakes can spoof video and voice. Never bypass standard multisig verification procedures under urgency."
    ),

    # --- 6. Bridges, L2s & Cross-Chain Risks (P26-P30) ---
    q(
        "P26", "bridge_cross_chain_hack",
        "Sending Funds to Your Safe Multisig Address on Another EVM Chain",
        "You have a Gnosis Safe smart-contract wallet at `0xABC...123` on Ethereum Mainnet. Without checking if it's deployed on Optimism, you send $15,000 USDC from an exchange to `0xABC...123` on Optimism. What's the danger?",
        [
            ("No problem, all EVM chains share the exact same addresses, so it works just like MetaMask!", False,
             "Funds Can Be Permanently Trapped if Deployment Factory Differs!",
             "Unlike EOAs (MetaMask), smart-contract wallets (Safe/AA) are deployed at deterministic addresses based on factory + initcode + chain. On chains with different Safe versions or zkSync/Starknet, you may NOT be able to redeploy at `0xABC...123`, trapping the $15,000 forever!", 100),
            ("Only send to a smart-contract wallet on a chain where you have ALREADY verified it is deployed and under your control.", True,
             "Safe! You Know EOA vs Smart-Contract Addresses",
             "EOA addresses work across EVM chains automatically, but smart-contract wallets (Safe/AA) must be verified/deployed on each target chain first.", 0)
        ],
        "Never send funds to a Safe/smart-contract wallet address on a new chain without verifying it is deployed there first."
    ),
    q(
        "P27", "bridge_cross_chain_hack",
        "Holding Third-Party Bridged Stablecoins (`anyUSDC`) Long-Term",
        "You bridged $20,000 USDC to an alt-L1 using a third-party lock-and-mint bridge (receiving `anyUSDC`) instead of native Circle CCTP `USDC`. Six months later, that bridge's validator keys are compromised. What happens to your `anyUSDC`?",
        [
            ("Nothing. USDC is always backed 1:1 by Circle regardless of how I bridged it.", False,
             "Your Bridged `anyUSDC` Depegs by 85%+ Overnight!",
             "Circle only backs NATIVE USDC, not third-party wrapped IOUs. When a bridge like Multichain or Harmony Horizon gets drained ($3.7B+ in bridge hacks in our dataset), the wrapped tokens lose their backing and collapse.", 85),
            ("Swap bridged IOUs into native assets (like native CCTP USDC) for long-term holding.", True,
             "Safe! You Eliminated Bridge Counterparty Risk",
             "Always distinguish native tokens from third-party bridged IOUs when holding long-term.", 0)
        ],
        "Third-party bridged tokens are IOUs backed by the bridge vault, if the bridge is hacked, they can depeg to near zero."
    ),
    q(
        "P28", "bridge_cross_chain_hack",
        "Cross-Chain Signature Replay Attack",
        "You sign an off-chain authorization on a small sidechain for a custom dApp whose EIP-712 domain separator omits `chainId`. You hold the same tokens on Ethereum Mainnet. What's the risk?",
        [
            ("Zero risk, signatures on a sidechain only work on that sidechain.", False,
             "Attacker Replays Your Sidechain Signature on Ethereum Mainnet!",
             "Without `chainId` in the signed domain, the exact same cryptographic signature is valid on EVERY EVM chain where that contract exists, letting an attacker replay it on Mainnet to drain your real funds.", 100),
            ("Always check that EIP-712 signatures include the exact `chainId` and `verifyingContract` before signing.", True,
             "Safe! You Checked Domain Separation",
             "Proper EIP-712 domain separation (`chainId` + `verifyingContract`) prevents cross-chain replay attacks.", 0)
        ],
        "Always verify `chainId` is bound inside EIP-712 typed-data signatures to prevent cross-chain replay attacks."
    ),
    q(
        "P29", "fake_wallet_phishing",
        "Punycode / Homograph Lookalike Official L2 Bridge",
        "You click a link to an L2 bridge in a Discord announcement. The URL bar looks like `brídge-arbitrum.io` (with an accented `í` / Cyrillic character, rendered as `xn--...`). What is this?",
        [
            ("Just an international mirror of the official bridge.", False,
             "IDN Homograph Phishing Site Drains Your Bridge Deposit!",
             "Attackers register lookalike Unicode/punycode domains (hundreds of `xn--...` domains are in our CryptoScamDB dataset!) that visually mimic official URLs to steal deposits or trigger drainers.", 100),
            ("Never trust lookalike links, only use your saved bookmark or verified links from DefiLlama/L2BEAT.", True,
             "Safe! You Spotted a Homograph Domain",
             "Bookmark official bridge URLs or navigate via trusted directories like L2BEAT/DefiLlama.", 0)
        ],
        "Watch for punycode/lookalike characters in URLs. Always navigate to bridges via saved bookmarks or L2BEAT/DefiLlama."
    ),
    q(
        "P30", "bridge_cross_chain_hack",
        "Using an Unaudited High-Yield 'Fast Bridge' Pool",
        "A brand-new cross-chain bridge offers 45% APY to LP your ETH into its liquidity pool. Its message verification relies on a 1-of-1 off-chain relayer EOA. What happens if that relayer key leaks?",
        [
            ("Only pending bridge transfers are affected; my LP ETH is safe.", False,
             "Forged Withdrawal Messages Drain 100% of the LP Pool!",
             "A compromised relayer signs forged cross-chain withdrawal proofs (just like the Ronin $624M and Nomad $190M hacks), draining every single ETH from the bridge liquidity pool.", 100),
            ("Check bridge security architecture on L2BEAT before LPing or bridging large amounts.", True,
             "Safe! You Evaluated Bridge Trust Assumptions",
             "Never LP into a bridge secured by a single EOA relayer, check L2BEAT's risk analysis first.", 0)
        ],
        "Bridge LP pools inherit the weakest link of the bridge's verification mechanism. Check L2BEAT before trusting any bridge."
    ),

    # --- 7. Tokenomics, Liquidity & On-Chain Deception (P31-P35) ---
    q(
        "P31", "malicious_token_honeypot",
        "Post-Launch Dynamic Honeypot (`setSellTax` / `setMaxTx`)",
        "You ran a new meme coin through a honeypot checker at launch and it passed with 0% buy/sell tax! However, the contract is NOT renounced and has an `onlyOwner` function `setFees(uint256)` with no upper cap. You ape $5,000. What can happen 2 hours later?",
        [
            ("It passed the honeypot scanner, so it's permanently safe to sell.", False,
             "Dev Flips Sell Tax to 99% After Launch. Your $5,000 Is Trapped!",
             "Sophisticated scammers pass initial honeypot checks cleanly to attract buyers, then call `setFees(99)` or `blacklist()` once liquidity builds, turning a normal token into an instant honeypot.", 100),
            ("Always check if ownership is renounced and whether mutable fee/blacklist/pause functions exist in the verified source code.", True,
             "Safe! You Checked Beyond the Launch Scan",
             "A clean launch scan only reflects the contract's CURRENT state, unrenounced owner privileges can weaponize it later.", 0)
        ],
        "A token that passes a honeypot scan today can become a honeypot tomorrow if the owner retains uncapped fee or blacklist powers."
    ),
    q(
        "P32", "rug_pull_exit_scam",
        "Bundled Insider Wallets Disguised as 'Fair Launch'",
        "A new token claims 'Fair Launch! Liquidity 100% Burned! Top holder only has 1.8%!' You check Bubblemaps / on-chain funding and notice 28 wallets all bought in Block 0, all funded by the exact same fresh CEX hot wallet seconds earlier, holding 52% combined. What is this?",
        [
            ("Just 28 lucky early snipers, since liquidity is burned, it can't rug!", False,
             "Coordinated Insider Dump Crashes the Token -95%!",
             "Burning LP only stops an LP pull, it does NOT stop a team holding 52% across 28 Sybil wallets from dumping onto retail buyers until the liquidity pool is completely drained.", 95),
            ("Avoid bundled insider launches, always inspect holder clusters (Bubblemaps) and Block-0 funding sources.", True,
             "Safe! On-Chain Cluster Analysis Saved You",
             "'LP Burned' does NOT prevent a supply dump when insiders control hidden wallet clusters.", 0)
        ],
        "'Burned liquidity' cannot protect you from a hidden insider cluster dumping 50%+ of the supply into the pool."
    ),
    q(
        "P33", "wrong_network_address_error",
        "Vanity Address Poisoning Matching First 6 & Last 6 Characters",
        "You're moving $50,000 WBTC to your cold wallet `0xd9A1b0...853a91`. You glance at your recent transaction history, verify the first 6 (`0xd9A1b0`) AND last 6 (`853a91`) characters match, and copy-paste it. What could go wrong?",
        [
            ("Matching 6 front + 6 back characters is practically impossible to forge, it's definitely mine!", False,
             "Hit by GPU Vanity Poisoning. Just Like the $71M WBTC Heist!",
             "In May 2024, a pro trader lost $71,000,000 in WBTC to this exact attack: GPU farms generate lookalike addresses matching 6+ front AND back characters in minutes and plant a dusting tx in your history. The middle characters belong to the attacker!", 100),
            ("NEVER copy from transaction history, always use a verified Address Book / ENS / hardware-verified address and check the MIDDLE characters too.", True,
             "Safe! You Defeated High-End Vanity Poisoning",
             "Checking only the prefix and suffix is no longer enough, never copy addresses from transaction history.", 0)
        ],
        "GPU vanity generators easily match 6+ prefix AND suffix characters. Never copy recipient addresses from transaction history."
    ),
    q(
        "P34", "wrong_network_address_error",
        "Zero-Value `transferFrom` Spoof in Your Explorer History",
        "You see a `0 USDT` outgoing transfer on Etherscan FROM your own wallet to a lookalike address, even though you never signed any transaction! Does this mean your private key is hacked?",
        [
            ("Yes! Panic and immediately rush to move all funds to a random new wallet!", False,
             "You Fell for the Trap, and Rushed Into a Mistake!",
             "Anyone on Ethereum can call `transferFrom(yourAddress, scammerAddress, 0)` on USDT/USDC because transferring `0` requires zero approval! Scammers do this to inject their lookalike address into your Etherscan history so you accidentally copy it later (or panic).", 50),
            ("Stay calm, zero-value `transferFrom` spoofing does NOT mean your wallet is compromised; just ignore it and never copy addresses from history.", True,
             "Safe! You Understand ERC-20 Zero-Transfer Spoofing",
             "Knowing how zero-value `transferFrom` works prevents both panic and address-poisoning losses.", 0)
        ],
        "Zero-value `transferFrom` entries on Etherscan don't require your key, they're address-poisoning bait. Stay calm and ignore them."
    ),
    q(
        "P35", "malicious_token_honeypot",
        "Spoofed `USDC` Token Contract in an OTC Swap",
        "An OTC counterparty offers to swap 10,000 `USDC` for your ETH via a peer-to-peer escrow link. The token symbol displays as `USDC`, has the blue USDC logo, and shows `10,000.00`, but its contract address doesn't match Circle's official `0xA0b8...eB48`. What happens?",
        [
            ("Accept it, the escrow shows the blue USDC logo and `10,000` balance.", False,
             "You Traded Real ETH for Worthless Fake `USDC`!",
             "Anyone can deploy an ERC-20 token named `USDC` and mint 10,000,000 of it for $2 in gas. Token names, symbols, and logos are NOT unique on-chain, only the contract address is.", 100),
            ("Always verify the exact token contract address against CoinGecko/Etherscan verified listings before any OTC/DEX trade.", True,
             "Safe! You Verified the Contract Address",
             "In crypto, identity is the contract address, never trust a token's name, ticker, or icon alone.", 0)
        ],
        "Token names, tickers, and icons can be cloned by anyone. Always verify the exact token contract address."
    ),

    # --- 8. NFT, Ordinals, Solana & Non-EVM Traps (P36-P40) ---
    q(
        "P36", "fake_airdrop_drainer",
        "Solana `SetAuthority` Instruction Hidden in a Free Mint",
        "On Solana, you connect to a 'Free Partner Mint' site. Your wallet simulation fails to load ('Unable to simulate'), and the transaction includes an instruction calling `Tokenkeg.. SetAuthority` on your USDC token account. What happens if you approve?",
        [
            ("Approve it, it's just initializing my NFT mint account.", False,
             "You Permanently Transferred Ownership of Your USDC Token Account!",
             "Solana drainers use `SetAuthority` to hand control of your SPL token accounts directly to the attacker, bypassing normal transfer checks and letting them empty your USDC/SOL.", 100),
            ("Reject immediately, never approve a Solana transaction with failed simulation or unexpected `SetAuthority` / `Assign` instructions.", True,
             "Safe! You Caught a Solana `SetAuthority` Drainer",
             "If a Solana wallet simulation fails or shows `SetAuthority` on an unrelated token account, abort immediately.", 0)
        ],
        "On Solana, `SetAuthority` and `Assign` instructions can permanently hand your token accounts to a drainer. Never sign failed simulations."
    ),
    q(
        "P37", "fake_airdrop_drainer",
        "Solana Simulation-Spoofing (Time/Slot-Sensitive Drainer)",
        "A suspicious Solana claim site passes your wallet simulation showing `+0.1 SOL`, but you notice the site keeps asking you to retry signing if it takes more than 2 seconds, and the program is unverified. What technique might it be using?",
        [
            ("Just Solana network congestion, keep clicking Approve until it lands!", False,
             "On-Chain State Flip Turned a '+0.1 SOL' Sim Into a Full Drain!",
             "Advanced Solana drainers flip a state flag on-chain right after your wallet simulates (or check block/slot conditions), so the simulation shows a profit while the actual confirmed execution drains your SOL!", 100),
            ("Never interact with unverified claim sites on your main wallet, only test unknown Solana dApps with a near-empty burner wallet.", True,
             "Safe! Burner-Wallet Isolation Defeats Sim Spoofing",
             "Even accurate simulations can be bypassed by state-flipping programs, wallet isolation is your ultimate shield.", 0)
        ],
        "Malicious programs can spoof wallet simulations by flipping on-chain state right after preview. Always use a burner wallet for untrusted sites."
    ),
    q(
        "P38", "trust_trading_giveaway",
        "Accepting an Unconfirmed 0-Conf Bitcoin RBF Payment OTC",
        "You're selling $5,000 worth of ETH in person/OTC for Bitcoin. The buyer shows the BTC transaction pending in the mempool with `RBF (Replace-By-Fee)` enabled and asks you to release your ETH now because 'it's already broadcast!' What do you do?",
        [
            ("Release the ETH. I can see the pending Bitcoin transaction on mempool.space!", False,
             "Buyer Double-Spent the Unconfirmed BTC Back to Themselves!",
             "With RBF enabled, the buyer broadcasts a second transaction spending the same UTXO back to their own wallet with a higher fee, canceling your pending payment after you already sent your ETH!", 100),
            ("Wait for at least 1-3 on-chain Bitcoin block confirmations before releasing funds in any OTC trade.", True,
             "Safe! You Prevented an RBF Double-Spend",
             "An unconfirmed 0-conf Bitcoin transaction is NOT final payment, always wait for block confirmations.", 0)
        ],
        "Never treat an unconfirmed 0-conf Bitcoin transaction (especially with RBF) as final. Wait for block confirmations."
    ),
    q(
        "P39", "wrong_network_address_error",
        "Spending a Bitcoin Wallet Holding Ordinals in a Non-Ordinal Wallet",
        "You received a valuable Bitcoin Ordinal inscription on a Taproot address, then import that seed phrase into a standard BTC wallet that isn't Ordinal-aware and send 0.05 BTC to an exchange. What can happen?",
        [
            ("The Ordinal stays safe because inscriptions can't be spent as regular BTC.", False,
             "You Accidentally Spent Your Rare Ordinal as a Mining Fee / Exchange Deposit!",
             "Bitcoin wallets that aren't Ordinal-aware treat inscribed UTXOs as ordinary satoshis. Sending BTC can sweep your valuable Ordinal straight into a miner fee or an exchange's hot wallet, losing it forever.", 100),
            ("Always isolate Ordinals/Runes in dedicated Ordinal-aware wallets (like Xverse/UniSat) and never mix them with regular spending UTXOs.", True,
             "Safe! Proper UTXO Isolation",
             "Keep Ordinal/Rune UTXOs strictly separated from normal BTC spending wallets.", 0)
        ],
        "Non-Ordinal-aware Bitcoin wallets can accidentally spend rare inscriptions as regular BTC or miner fees. Keep them isolated."
    ),
    q(
        "P40", "impersonation_social_engineering",
        "Compromised Discord Announcement Webhook ('Stealth Mint Live!')",
        "An official NFT project's locked `#announcements` channel suddenly posts: 'SURPRISE FREE STEALTH MINT! ONLY 500 SPOTS: LIVE FOR 10 MINUTES!' with chat channels muted so nobody can reply. What's happening?",
        [
            ("Mint fast before the 500 spots sell out, it's in the locked `#announcements` channel!", False,
             "Compromised Admin/Webhook Posted a Wallet Drainer!",
             "Hackers compromise a mod's account or Discord webhook, mute general chat so victims can't warn others, and post an urgent '10-minute stealth mint' drainer link.", 100),
            ("Never rush into a 'surprise mint', cross-check the founder's X, official website, and community chat before connecting any wallet.", True,
             "Safe! You Recognized the Classic Discord Hack Pattern",
             "Artificial 10-minute urgency + muted channels in Discord is the #1 sign of a compromised server.", 0)
        ],
        "Surprise '10-minute stealth mints' with muted Discord channels are almost always compromised webhooks/admins. Cross-verify first."
    ),

    # --- 9. CEX, OTC, Privacy & Custody Edge Cases (P41-P45) ---
    q(
        "P41", "cex_hack_custody_failure",
        "Third-Party Trading Bot Asking for Exchange API With Withdrawal Rights",
        "You want to connect a grid-trading bot to your exchange account. The setup guide asks you to generate an API key with `Enable Spot Trading` AND `Enable Withdrawals`, with no IP whitelist. What's the danger?",
        [
            ("Enable both, the bot might need to rebalance funds.", False,
             "Leaked Bot API Keys Drain Your Entire Exchange Account!",
             "Even if the bot isn't malicious, if its server is breached (like the 3Commas API key leak), attackers immediately drain every account with withdrawal-enabled API keys, or even abuse trade-only keys via wash-trading illiquid pairs.", 100),
            ("NEVER enable withdrawals on trading API keys, always bind an IP whitelist, and restrict keys to a small sub-account.", True,
             "Safe! Least-Privilege API Security",
             "Use trade-only, IP-restricted API keys on an isolated sub-account with only the capital you intend to bot-trade.", 0)
        ],
        "Never enable withdrawal permissions on exchange API keys. Always use IP whitelisting and isolated sub-accounts."
    ),
    q(
        "P42", "impersonation_social_engineering",
        "P2P Crypto Sale Paid From a Third-Party Bank Account (Triangulation Scam)",
        "You're selling $3,000 USDT on a P2P marketplace. The money arrives in your bank account instantly, EXCEPT the bank sender's name doesn't match the verified P2P buyer's name. The buyer says 'I used my cousin's bank, please release USDT!' What do you do?",
        [
            ("Release the USDT, the $3,000 is already sitting in my bank account!", False,
             "Stolen Bank Funds Clawed Back & Your Bank Account Frozen!",
             "In a triangulation scam, the fraudster tricked an innocent third-party victim into wiring $3,000 to YOUR bank account. Once you release the USDT, the victim reports fraud, the bank reverses/freezes your account, and you lose both the USDT and the cash!", 100),
            ("Refuse to release and open a P2P dispute. NEVER accept third-party bank transfers where the sender name doesn't match the verified buyer.", True,
             "Safe! You Blocked a P2P Triangulation Scam",
             "Strict sender-name matching protects you from unwittingly receiving stolen fiat and suffering bank freezes.", 0)
        ],
        "In P2P trading, NEVER accept payments from a bank account whose name doesn't match the verified buyer."
    ),
    q(
        "P43", "cex_hack_custody_failure",
        "Trusting 'Proof of Reserves' Without 'Proof of Liabilities'",
        "A centralized yield platform publishes a wallet list showing $500M in on-chain reserves ('Proof of Reserves!') and offers 14% APY on BTC. However, they don't publish audited Proof of Liabilities. Does this prove they are solvent?",
        [
            ("Yes, you can literally see $500M on-chain, so user funds are 100% backed!", False,
             "Platform Owes $900M in Hidden Liabilities & Freezes Withdrawals!",
             "Showing $500M in assets means nothing if the platform owes customers and lenders $900M (or borrowed the $500M for a 1-day snapshot). Without cryptographic Proof of Liabilities, solvency is unproven.", 100),
            ("Treat Proof of Reserves without Proof of Liabilities as incomplete, keep long-term funds in self-custody.", True,
             "Safe! You Understand Real Solvency Audits",
             "Assets without liabilities cannot prove solvency. Self-custody eliminates exchange insolvency risk completely.", 0)
        ],
        "Proof of Reserves without Proof of Liabilities does not prove solvency, an exchange can hold $500M while owing $1B."
    ),
    q(
        "P44", "private_key_seed_leak",
        "Consolidating Unknown 'Dust' UTXOs With Your Cold Storage",
        "A tiny 546-satoshi deposit from an unknown address appears in your Bitcoin wallet. You're about to sweep your entire cold storage + that dust UTXO together into one transaction. What's the risk?",
        [
            ("Sweeping the dust steals my private key.", False,
             "It Doesn't Steal Your Key. It De-Anonymizes Your Entire Wealth!",
             "Dusting attacks don't hack your key directly, but spending that dust alongside your main UTXOs links all your addresses together on-chain, allowing analytics firms or physical attackers to map your total net worth.", 30),
            ("Use Coin Control to freeze/mark unknown dust UTXOs as 'Do Not Spend' so they never merge with your main holdings.", True,
             "Safe! Smart UTXO Privacy Hygiene",
             "Marking dust UTXOs as frozen ('Do Not Spend') preserves your on-chain privacy without risk.", 0)
        ],
        "Bitcoin dusting attacks aim to de-anonymize your wallet cluster when you consolidate UTXOs. Freeze dust with Coin Control."
    ),
    q(
        "P45", "private_key_seed_leak",
        "Using Your Real Home Address & Public Doxxed Identity With Big Holdings",
        "You post screenshots of your 6-figure crypto portfolio on X under your real name and ordered a hardware wallet to your home address (which later leaked in a vendor database breach). What's the overlooked threat?",
        [
            ("As long as my hardware wallet PIN is strong, I'm 100% untouchable.", False,
             "Targeted Spear-Phishing & Physical '$5 Wrench' Risk!",
             "Publicly linking real identity + home address + large crypto balances makes you a prime target for physical coercion, targeted mail-phishing (fake Ledger letters in physical mail!), and SIM-swaps.", 100),
            ("Practice strict personal OpSec: never flex balances publicly, use a PO box/separate email/phone for crypto purchases, and consider a BIP-39 passphrase.", True,
             "Safe! Real-World OpSec Matters as Much as Cryptography",
             "Privacy is security. Keep holdings private, use alias emails/PO boxes for crypto hardware, and avoid public flexing.", 0)
        ],
        "Strong cryptography can't protect against physical coercion or targeted spear-phishing if you publicly broadcast your wealth and address."
    ),

    # --- 10. Incident Response & Recovery Traps (P46-P50) ---
    q(
        "P46", "private_key_seed_leak",
        "Sending Gas ETH to a Compromised Wallet to Rescue Staked Tokens",
        "Your hot wallet's seed phrase was leaked and a sweeper bot drained your ETH, but you still have $12,000 of tokens staked in a DeFi contract that unlock tomorrow. You plan to send 0.05 ETH for gas so you can click Unstake. What will happen?",
        [
            ("Send 0.05 ETH and click Unstake super fast before the hacker notices!", False,
             "Automated Sweeper Bot Steals Your Gas ETH in the Exact Same Block!",
             "Human clicking can NEVER beat an automated sweeper bot watching the mempool. Every time you send ETH for gas, the bot immediately sweeps it out before your unstake transaction can execute.", 100),
            ("Do NOT send gas normally, use a Flashbots / private bundle (or whitehat rescue service like SEAL 911) to atomically fund gas + unstake + transfer out in one block.", True,
             "Safe! You Know Flashbots Atomic Rescue",
             "Flashbots bundles execute sponsor-gas + unstake + transfer atomically in a single private block so sweeper bots can't front-run you.", 0)
        ],
        "Never send gas ETH normally to a sweeper-compromised wallet. Use a Flashbots private bundle or SEAL 911 whitehat rescue."
    ),
    q(
        "P47", "impersonation_social_engineering",
        "'Whitehat Crypto Recovery Specialist' DMing After a Hack",
        "You posted on X/Reddit asking for help after losing $8,000 to a phishing site. Within 3 minutes, three accounts reply saying 'Message @CyberTrace_Recovery on Telegram, they recovered my $15k in 2 hours using blockchain reversal!' What is this?",
        [
            ("Reach out and pay their $400 'node tracing fee', maybe they can get my $8,000 back!", False,
             "Double-Scammed by a Recovery Scammer!",
             "Nobody can 'reverse' a confirmed blockchain transaction. Recovery scammers scrape social media for hack victims and steal even more money via fake 'tracing fees', 'smart contract unlock fees', or another wallet drainer.", 100),
            ("Block and report all recovery DMs, only file official reports (IC3, local police, Chainabuse) or contact verified volunteer groups like SEAL 911.", True,
             "Safe! You Avoided Getting Scammed Twice",
             "Anyone DMing you promising guaranteed crypto recovery for a fee is a 100% guaranteed secondary scammer.", 0)
        ],
        "No stranger on X, Reddit, or Telegram can 'reverse' a crypto hack. Recovery DMs are always secondary scams."
    ),
    q(
        "P48", "fake_airdrop_drainer",
        "Revoking Token Approvals Only on Ethereum Mainnet",
        "You accidentally connected and signed approvals on a shady site while switching networks. You immediately go to `revoke.cash`, revoke all approvals on Ethereum Mainnet, and breathe a sigh of relief. What might you have missed?",
        [
            ("Nothing, revoking on Ethereum Mainnet revokes my wallet across all EVM chains.", False,
             "Attacker Drains Your Arbitrum, Base & Polygon Balances Instead!",
             "Token approvals are stored per-chain! Revoking on Ethereum Mainnet leaves malicious approvals completely active on Arbitrum, Optimism, Base, Polygon, and BNB Chain.", 100),
            ("Check and revoke approvals on EVERY chain where you hold assets (Ethereum, Arbitrum, Base, Optimism, Polygon, BNB, etc.).", True,
             "Safe! Full Multi-Chain Revocation",
             "Always audit and revoke approvals across every L1/L2 chain you actively use.", 0)
        ],
        "Token approvals are chain-specific. After any scare, check `revoke.cash` on EVERY EVM chain you use."
    ),
    q(
        "P49", "private_key_seed_leak",
        "Creating 'Account 2' Inside a Compromised MetaMask Wallet",
        "Your MetaMask `Account 1` got drained after you accidentally leaked your 12-word seed phrase. To start fresh, you click '+ Add Account' in MetaMask to create `Account 2` (a brand-new address!) and deposit $5,000 there. What happens?",
        [
            ("Safe - `Account 2` has a completely different public address than `Account 1`!", False,
             "Account 2 Is Derived From the EXACT SAME Compromised Seed Phrase!",
             "HD wallets derive Account 1, Account 2, Account 3.. all deterministically from the SAME 12-word master seed! The attacker's sweeper bot monitors multiple derivation paths and drains Account 2 immediately.", 100),
            ("Abandon the entire compromised wallet, uninstall/reset and generate a brand-new 12/24-word seed phrase (ideally on a hardware wallet).", True,
             "Safe! You Understand HD Wallet Derivation",
             "Once a seed phrase is compromised, EVERY derived account under it is permanently burned. Generate a brand-new seed.", 0)
        ],
        "Creating 'Account 2' inside a compromised wallet still uses the same leaked master seed phrase. Always generate a brand-new seed."
    ),
    q(
        "P50", "smart_contract_exploit",
        "Ignoring an Official Protocol 'Migrate From Vulnerable V1' Alert",
        "A reputable DeFi protocol you deposited $10,000 into 8 months ago announces on official X/Discord (verified by multiple security researchers) that a critical bug was found in V1 contracts and users must revoke + withdraw immediately. You think 'I'll do it next weekend.' What's the risk?",
        [
            ("It's been safe for 8 months, waiting a few days won't matter.", False,
             "Copycat Exploiters Drain Unmigrated V1 Funds Within Hours!",
             "Once a vulnerability or whitehat disclosure becomes public (or a patch is pushed to GitHub), blackhat bots reverse-engineer the fix within minutes and drain every remaining user who didn't withdraw or revoke.", 100),
            ("Verify the alert through multiple official channels (never random reply links!) and withdraw/revoke promptly using the verified interface.", True,
             "Safe! Fast, Verified Incident Response",
             "Active DeFi users should monitor security alerts for protocols they hold and act quickly, while always verifying links independently.", 0)
        ],
        "When a real DeFi vulnerability is disclosed, copycat exploiters move fast. Verify official alerts and withdraw/revoke promptly."
    ),
    # --- 11. Leverage, Restaking & Stablecoin Traps (P51-P55) ---
    q(
        "P51", "oracle_price_manipulation",
        "10x Leveraged Looping of a Liquid Restaking Token (LRT)",
        "You deposit a Liquid Restaking Token (like ezETH) into a lending protocol, borrow ETH against it, swap for more LRT, and loop 10x to farm points because 'LRTs always trade 1:1 with ETH.' Withdrawals aren't enabled yet. What happens if whales dump the LRT on DEXs?",
        [
            ("It's pegged to ETH, so a temporary DEX dip can't liquidate me.", False,
             "Temporary LRT Depeg Liquidates Your Entire 10x Position!",
             "When LRT withdrawals are locked or queued, a wave of selling can push the DEX price down 5-15% below ETH. Even if the peg recovers an hour later, your 10x looped position is already forcibly liquidated at the bottom.", 100),
            ("Never run tight leverage on staked/restaked derivatives when instant redemption isn't live; keep a wide health factor buffer.", True,
             "Safe! You Respected Secondary-Market Depeg Risk",
             "Even fully backed derivatives can briefly depeg in secondary pools and wipe out tight loops.", 0)
        ],
        "Looped leverage on staked or restaked tokens can be wiped out by a brief DEX depeg even if the underlying asset is solvent."
    ),
    q(
        "P52", "governance_market_manipulation",
        "Cross-Margin vs. Isolated-Margin Blowup on an Exchange",
        "You keep $40,000 of spot BTC in your exchange futures account using Cross Margin, and open a 'small' 20x leveraged altcoin trade. Overnight, the altcoin drops 45% in a flash crash. What happens to your BTC?",
        [
            ("Only the small margin I put into the altcoin trade is lost; my BTC is untouched.", False,
             "Cross Margin Drains Your Entire $40,000 BTC Stack!",
             "In Cross Margin mode, your ENTIRE account balance acts as shared collateral for every open position. A sudden wick in one volatile altcoin automatically eats through your BTC collateral until the whole account is liquidated.", 100),
            ("Use Isolated Margin (or keep long-term BTC in cold storage completely separate from leveraged trading accounts).", True,
             "Safe! Strict Collateral Isolation",
             "Isolated Margin caps your max loss to the specific trade, and cold storage keeps long-term BTC untouchable.", 0)
        ],
        "Cross Margin exposes your entire account balance to a single bad trade. Use Isolated Margin and keep spot holdings off derivatives accounts."
    ),
    q(
        "P53", "rug_pull_exit_scam",
        "Algorithmic Stablecoin Offering 20% 'Risk-Free' Yield",
        "A booming ecosystem launches an algorithmic stablecoin backed primarily by its own volatile sister governance token, paying 20% APY to depositors. Everyone calls it 'too big to fail.' What happens during a market panic?",
        [
            ("It's a stablecoin backed by smart contracts, so it will always stay at $1.00.", False,
             "Reflexive Death Spiral Wipes Out 99% of Your Savings!",
             "Just like Terra/UST ($40B collapse), when users rush to redeem the algorithmic stablecoin for the sister token, hyperinflation crashes the sister token to near zero, breaking the peg permanently.", 99),
            ("Distinguish fully collateralized/fiat-backed stablecoins from undercollateralized algorithmic designs, and treat high 'stablecoin' APYs as high risk.", True,
             "Safe! You Spotted Reflexive Death-Spiral Risk",
             "Sustainable 20% risk-free yield on dollars does not exist. Always verify what actually backs a stablecoin.", 0)
        ],
        "Algorithmic stablecoins backed by their own governance token can enter an irreversible death spiral during market stress."
    ),
    q(
        "P54", "governance_market_manipulation",
        "Perpetual Funding-Rate Bleed While Holding a Leveraged Long",
        "During a euphoric bull run, you open a 5x leveraged perpetual long and forget about it for 2 months while funding rates stay at +0.08% every 8 hours. The coin's price ends up flat. What happened to your margin?",
        [
            ("Price is flat, so my P&L is basically $0.", False,
             "Funding Fees Quietly Ate Nearly 70% of Your Margin!",
             "At +0.08% every 8 hours (0.24%/day) on a 5x position, you pay ~1.2% of your margin EVERY DAY (~72% over 60 days) to short holders, steadily pushing your liquidation price closer until you get wiped even in a sideways market.", 70),
            ("Always monitor perpetual funding rates and hold spot assets instead of perps for multi-week/multi-month positions.", True,
             "Safe! You Accounted for Carry Cost",
             "Perpetual futures are designed for short-term trades, not passive long-term holding during high funding.", 0)
        ],
        "High perpetual funding rates silently drain your margin every 8 hours. Use spot for long-term holds."
    ),
    q(
        "P55", "smart_contract_exploit",
        "Auto-Deleveraging (ADL) During a Violent Flash Crash",
        "You have a wildly profitable short hedge on a small derivatives exchange during a sudden 60% market crash, offsetting losses on your spot holdings. Suddenly your winning short gets force-closed mid-crash. Why?",
        [
            ("A software glitch that the exchange will refund later.", False,
             "Auto-Deleveraging Closed Your Hedge Right When You Needed It Most!",
             "When an exchange's insurance fund runs dry during extreme volatility, ADL forcibly closes the most profitable traders' positions to cover bankrupt counterparties, leaving your spot portfolio unhedged mid-crash.", 60),
            ("Hedge large portfolios on deeply liquid venues with large insurance funds, and never assume a small exchange's short hedge is guaranteed during a crash.", True,
             "Safe! You Understand Exchange Tail-Risk Mechanics",
             "Venue liquidity and insurance fund depth matter most during black-swan crashes.", 0)
        ],
        "During extreme crashes, Auto-Deleveraging (ADL) on thin exchanges can forcibly close your winning hedge."
    ),

    # --- 12. Browser, Extension & WalletConnect Traps (P56-P60) ---
    q(
        "P56", "malware_infostealer",
        "Fake Wallet Extension Cloned on the Chrome Web Store",
        "You set up a new laptop and search the Chrome Web Store for 'Rabby Wallet' or 'Phantom'. The top result has the exact logo, 4.9 stars, and 3,000 reviews, published by 'Rabby Support Team'. What should you do?",
        [
            ("Install it right away since it's on the official Chrome Web Store with 4.9 stars.", False,
             "Fake Extension Steals Your Seed Phrase the Moment You Import!",
             "Scammers regularly slip cloned wallet extensions with fake reviews onto the Chrome Web Store. The instant you import your seed phrase or unlock your wallet, it sends your keys straight to the attacker.", 100),
            ("ONLY install wallet extensions by clicking the official link from the project's verified website/GitHub and checking user count + publisher.", True,
             "Safe! You Verified the Extension Source",
             "Never rely on Chrome Web Store search results alone. Always navigate from the official wallet website.", 0)
        ],
        "Fake wallet extensions regularly appear in browser store search results. Always install via links on the official project site."
    ),
    q(
        "P57", "malware_infostealer",
        "'Drag This Bookmarklet to Export Your Airdrop Points'",
        "A viral X thread shares a 'handy tool' for checking hidden airdrop points: 'Drag this button to your bookmarks bar, open your exchange/dApp tab, and click it!' What happens if you click that bookmarklet?",
        [
            ("It just reads my public score on the page.", False,
             "Bookmarklet Executes Malicious JavaScript Inside Your Logged-In Session!",
             "A bookmarklet runs arbitrary JavaScript (`javascript:...`) with full access to the open website's cookies, localStorage, session tokens, and DOM, hijacking your active session or injecting a fake wallet prompt.", 100),
            ("Never run untrusted bookmarklets or paste snippets into the browser DevTools Console.", True,
             "Safe! You Blocked a Self-XSS Attack",
             "Bookmarklets and DevTools console pastes run with full privileges inside your logged-in tab.", 0)
        ],
        "Never drag untrusted 'utility bookmarklets' or paste scripts into your browser console. That is a classic Self-XSS hijack."
    ),
    q(
        "P58", "fake_airdrop_drainer",
        "Lingering WalletConnect Session Popping Up Later",
        "Last week you scanned a WalletConnect QR code on a sketchy raffle site and forgot to disconnect. Today, while using a completely different app on your phone, a random 'Confirm Transaction' popup suddenly appears in your mobile wallet. What's happening?",
        [
            ("It must be from the app I'm currently using, so I'll approve it.", False,
             "Old Malicious WalletConnect Session Pushed a Remote Drain Request!",
             "Active WalletConnect sessions stay open in the background until you disconnect them. A scam site can push a malicious signature popup days later hoping you'll approve it by reflex while doing something else.", 100),
            ("Reject immediately, check the requesting dApp domain in the popup, and disconnect all old WalletConnect sessions in your wallet settings.", True,
             "Safe! Clean WalletConnect Hygiene",
             "Always disconnect WalletConnect sessions right after using a site and verify the requesting domain on every popup.", 0)
        ],
        "Old WalletConnect sessions can push signing popups days later. Disconnect sessions when done and always check the requesting domain."
    ),
    q(
        "P59", "fake_wallet_phishing",
        "Unicode Confusable ENS Name (`vitalìk.eth`)",
        "You're sending 3 ETH to a well-known ENS address someone typed in a Telegram chat: `alìce.eth` (with an accented `ì` or hidden zero-width character). Your wallet resolves it to an address. What's the trap?",
        [
            ("ENS names are unique and safe, so if it resolves, it's the real Alice.", False,
             "Homograph ENS Spoof Sent Your 3 ETH to a Scammer!",
             "Lookalike Unicode characters (Cyrillic `а`, accented `ì`, or invisible characters) resolve to completely different ENS registrations owned by scammers.", 100),
            ("Never copy ENS names from untrusted chats; type them manually yourself and verify the resolved 0x address against a trusted source.", True,
             "Safe! You Caught a Confusable ENS Spoof",
             "Always verify the resolved hex address when sending meaningful funds to an ENS name.", 0)
        ],
        "Lookalike Unicode characters can spoof ENS names. Type ENS names manually and verify the resolved 0x address."
    ),
    q(
        "P60", "fake_wallet_phishing",
        "Physical Snail-Mail Letter From 'Ledger Security Team'",
        "A professional printed letter arrives at your physical mailbox with the Ledger logo and a QR code: 'Mandatory Firmware Compliance Update. Scan this QR code and verify your 24-word recovery phrase by Friday to avoid device lock.' What is this?",
        [
            ("It came in physical mail to my real home address, so it must be legitimately from Ledger!", False,
             "Physical Mail Phishing Using a Leaked Customer Address Database!",
             "Attackers use leaked e-commerce shipping databases (like the 2020 Ledger Shopify leak) to send convincing physical letters with phishing QR codes designed to steal your 24-word seed phrase.", 100),
            ("Throw it away. No hardware wallet company will EVER ask for your 24-word phrase by mail, email, or QR code.", True,
             "Safe! Physical Mail Doesn't Equal Legitimacy",
             "Never enter your seed phrase anywhere because of a letter, email, or phone call, even if they know your real name and address.", 0)
        ],
        "Scammers use leaked shipping databases to send fake physical letters with phishing QR codes. Never share your seed phrase."
    ),

    # --- 13. Developer, Smart Contract & Validator Edge Cases (P61-P65) ---
    q(
        "P61", "smart_contract_exploit",
        "Metamorphic Smart Contract (`CREATE2` + `selfdestruct`)",
        "A DeFi project lets you inspect a clean, audited smart contract deployed via `CREATE2` that contains a `selfdestruct` path. Later, they ask users to keep depositing into the exact same address. What's the subtle risk on chains supporting `selfdestruct`?",
        [
            ("Once code is deployed at an Ethereum address, it can never change.", False,
             "Metamorphic Swap Replaced the Audited Code With a Drainer at the Same Address!",
             "Using `CREATE2` + `selfdestruct` (on chains/contexts where destruction still clears code), an attacker can destroy a clean contract and redeploy malicious code at the EXACT same address while keeping all existing user approvals!", 100),
            ("Check for `selfdestruct` / `delegatecall` and proxy patterns before trusting any contract address as 'immutable.'", True,
             "Safe! You Know Metamorphic Contract Risk",
             "True immutability requires verifying there is no proxy admin, `delegatecall` backdoor, or metamorphic redeploy path.", 0)
        ],
        "Always check whether a contract can be upgraded or replaced before assuming an audited address will stay safe forever."
    ),
    q(
        "P62", "malware_infostealer",
        "Typosquatted Web3 Library (`ethres` / `solna-web3`)",
        "You're quickly spinning up a Python/Node script to interact with your wallet and accidentally run `npm install ethres` (instead of `ethers`) or `pip install web3-py` (instead of `web3`). What can happen?",
        [
            ("It will just throw a 'package not found' error.", False,
             "Typosquatted Malicious Package Intercepted Your Private Key!",
             "Attackers register dozens of common typos of popular Web3 libraries on npm and PyPI. The fake package wraps the real library so everything appears to work while silently emailing your private key to the attacker!", 100),
            ("Double-check exact package spelling, weekly download counts, and official docs before installing any Web3 SDK.", True,
             "Safe! Supply-Chain Vigilance",
             "Always verify exact package names and lockfiles when working with crypto libraries.", 0)
        ],
        "Typosquatted npm/PyPI Web3 packages silently exfiltrate private keys while mimicking the real library. Always verify exact spelling."
    ),
    q(
        "P63", "rug_pull_exit_scam",
        "Staking Validator Quietly Raising Commission to 100% or Getting Slashed",
        "You delegated $30,000 of PoS tokens (like ATOM or SOL) to a brand-new 0% commission validator promising 'bonus airdrops' and never checked it again for a year. What are the two real risks?",
        [
            ("Zero risk: staking rewards are guaranteed and validators can't affect my stake.", False,
             "100% Commission Rug + Double-Sign Slashing Cuts Your Principal!",
             "Validators can raise commission from 0% to 100% overnight (taking all your yield), or if they run sloppy/malicious infrastructure and double-sign a block, the protocol SLASHES a percentage of your staked principal permanently.", 35),
            ("Delegate across multiple reputable, established validators with reasonable commission (5-10%), strong uptime, and low max-commission-change rules.", True,
             "Safe! Smart PoS Delegation Strategy",
             "Diversifying across reputable validators protects both your staking yield and your staked principal.", 0)
        ],
        "0% commission validators often raise fees to 100% or run risky setups that risk slashing. Diversify across reputable validators."
    ),
    q(
        "P64", "smart_contract_exploit",
        "Token Decimal Mismatch (6 vs. 8 vs. 18 Decimals) in a Manual Contract Call",
        "You're interacting directly with a smart contract on Etherscan 'Write Contract' to deposit 100 USDC (6 decimals). Out of habit from ETH (18 decimals), you enter `100000000000000000000` (100 * 10^18) instead of `100000000` (100 * 10^6). What happens if you have a large balance and approval?",
        [
            ("Etherscan automatically converts it to 100 USDC for you.", False,
             "You Attempted to Transfer 100 Trillion USDC (or Your Entire Balance)!",
             "Raw contract calls take base units with ZERO automatic decimal conversion. Mixing up 6 decimals (USDC/USDT), 8 decimals (WBTC), and 18 decimals (ETH/DAI) has caused countless accidental over-transfers and bot wipeouts.", 100),
            ("Always check `decimals()` on the token contract first and verify the human-readable simulation in your wallet before signing.", True,
             "Safe! You Checked `decimals()` First",
             "Never assume every ERC-20 token has 18 decimals. Always verify `decimals()` and simulate.", 0)
        ],
        "USDC/USDT use 6 decimals and WBTC uses 8, not 18. Always verify token decimals before making raw contract calls."
    ),
    q(
        "P65", "fake_airdrop_drainer",
        "NFT Delegation vs. Transfer Confusion (`delegate.xyz`)",
        "You want to claim a partner airdrop for an expensive NFT stored in your cold vault without exposing the cold wallet. A site asks you to 'connect your cold vault and click Transfer to our claim escrow.' What's the pro move?",
        [
            ("Transfer the NFT to the claim site's escrow so it can verify ownership.", False,
             "You Just Handed Your Cold-Vault NFT to a Scammer!",
             "Never transfer a vaulted NFT to an unknown claim contract. Real ecosystems use read-only delegation registries (like `delegate.xyz` or `warm.xyz`) so your cold wallet delegates claim rights to a hot burner wallet without the NFT ever leaving cold storage.", 100),
            ("Use an official delegation registry (`delegate.xyz`) from your cold wallet to a burner wallet, and NEVER move the NFT to an untrusted escrow.", True,
             "Safe! Cold-Vault Delegation Done Right",
             "Delegation lets a burner wallet prove ownership of cold-vault assets while the real NFT never moves.", 0)
        ],
        "Use `delegate.xyz` to claim perks with a burner wallet. Never transfer cold-storage NFTs into unknown 'claim escrow' contracts."
    ),

    # --- 14. Trading Bots, P2P, Scams & Real-World Losses (P66-P75) ---
    q(
        "P66", "private_key_seed_leak",
        "Importing Your Main Wallet Private Key Into a Telegram Sniper Bot",
        "You want to snipe new meme coins fast, so you open a popular Telegram trading bot and paste your main wallet's private key (holding $25,000) into the chat so you don't have to fund a new address. What's the risk?",
        [
            ("It's fine as long as I delete the Telegram message afterward.", False,
             "Bot Backend Stores Your Key, and a Bot Exploit Drains Your Entire $25,000!",
             "Telegram sniper bots hold your private key on their hot servers. Multiple major Telegram bots (like Maestro, Unibot, Banana Gun users) have suffered exploits or key leaks. Deleting the chat message does NOT erase the key from the bot's server!", 100),
            ("NEVER import your main wallet into any Telegram bot; always generate a fresh dedicated burner wallet and only fund it with small play money.", True,
             "Safe! Strict Burner-Wallet Discipline",
             "Treat any Telegram trading bot wallet as a custodial hot wallet and only keep small trading amounts in it.", 0)
        ],
        "Never import your main wallet into a Telegram trading bot. Only use a separate burner wallet funded with small amounts."
    ),
    q(
        "P67", "impersonation_social_engineering",
        "Selling Crypto P2P via Reversible Fiat (PayPal / Venmo / Zelle)",
        "Someone offers 8% above market price to buy $4,000 of USDT from you and pay via PayPal Goods & Services (or a hijacked Zelle/Venmo account). The payment shows up in your app. What's the trap?",
        [
            ("Easy 8% profit! I can see the $4,000 in my PayPal balance right now.", False,
             "Irreversible Crypto Sent, Reversible Fiat Charged Back 3 Days Later!",
             "Crypto is irreversible, while PayPal/Venmo/credit cards can be reversed via 'unauthorized transaction' or 'item not received' disputes. Three days later, PayPal claws back your $4,000 and your USDT is gone forever.", 100),
            ("Never sell crypto to strangers for reversible fiat payment methods, especially when they offer suspiciously generous premiums.", True,
             "Safe! You Spotted an Irreversible-vs-Reversible Arbitrage Scam",
             "Anyone offering above-market rates to pay via PayPal/Venmo is almost certainly planning a chargeback.", 0)
        ],
        "Never trade irreversible crypto for reversible fiat methods (PayPal, Venmo, stolen bank transfers) with strangers."
    ),
    q(
        "P68", "fake_airdrop_drainer",
        "'Claim Unclaimed ETH Gas Refund' Phishing Site",
        "A promoted post on X says: 'Ethereum Gas Rebate Live! Wallets active since 2021 can claim up to 1.8 ETH in unused gas refunds!' You connect your wallet and it asks you to sign a transaction to 'verify gas history.' What is it?",
        [
            ("Connect and claim! I've spent tons of ETH on gas since 2021!", False,
             "There Is No Such Thing as an 'Ethereum Gas Refund': Wallet Drained!",
             "Gas fees paid to Ethereum validators/burn are NEVER refunded by any foundation or rebate site. Every 'ETH Gas Refund' site is a pure wallet drainer.", 100),
            ("Ignore and report it. Paid blockchain gas fees are permanently spent and never refunded via claim portals.", True,
             "Safe! You Dodged the Classic Gas-Refund Drainer",
             "Gas refund claims are 100% fake drainers targeting active DeFi users.", 0)
        ],
        "There is no such thing as an 'Ethereum Gas Refund' claim site. Every single one is a wallet drainer."
    ),
    q(
        "P69", "fake_exchange_investment",
        "Paid 'VIP Alpha Signal Group' Pumping a Micro-Cap Coin",
        "You join a Telegram 'VIP Insider Signal' group where the admin announces: 'In 60 seconds we drop a 10x gem! Market buy fast!' The coin shoots up +180% in 15 seconds, you buy in, and 20 seconds later it crashes -85%. What happened?",
        [
            ("Bad luck, the market just turned right when I bought.", False,
             "You Were the Group Admin's Exit Liquidity!",
             "In coordinated pump-and-dump groups, the admins and inner circle buy the micro-cap token 10 minutes BEFORE the announcement, then dump their entire stack onto their own subscribers who rush in with market orders.", 85),
            ("Never chase countdown 'pump signals' or paid Telegram alpha calls; you are always last in line.", True,
             "Safe! You Refused to Be Exit Liquidity",
             "If a stranger is shouting 'BUY IN 60 SECONDS', they already bought and need you to buy their bags.", 0)
        ],
        "Countdown 'signal groups' are organized pump-and-dumps where the admins dump on their own members."
    ),
    q(
        "P70", "fake_exchange_investment",
        "Fake 'Private Seed / Pre-Sale Allocation' Telegram OTC Deal",
        "A well-known-sounding 'VC Syndicate' in a Telegram OTC group offers you a $10,000 allocation in a hyped upcoming token's private round at a 70% discount if you wire USDC to their 'SPV wallet' today. What's the risk?",
        [
            ("Jump in! Getting VC seed pricing before public launch is guaranteed profit!", False,
             "Fake SPV Wallet Vanishes With Your $10,000 USDC!",
             "Fake private-sale / SAFT syndicates on Telegram routinely impersonate VCs or oversell non-existent allocations, taking upfront USDC with zero legal recourse when TGE arrives.", 100),
            ("Never wire crypto to unverified Telegram 'private round' OTC deals without verifiable legal agreements, escrow, and direct founder confirmation.", True,
             "Safe! You Avoided a Fake OTC Allocation Scam",
             "Unverified Telegram 'seed round discounts' are a massive source of five-figure losses among experienced traders.", 0)
        ],
        "Never send crypto to unverified Telegram 'VC pre-sale' or 'private allocation' deals promising huge discounts."
    ),
    q(
        "P71", "private_key_seed_leak",
        "Saving Your Seed Phrase Inside a Cloud Password Manager",
        "Instead of writing your 24 words on paper, you store them in a cloud-synced password manager protected by a reused master password (just like the 2022 LastPass vault breach). What's the long-term danger?",
        [
            ("It's encrypted in a password manager, so it's just as safe as offline metal.", False,
             "Cloud Vault Breach + Offline Brute-Force Drains Your Cold Storage Years Later!",
             "After the 2022 LastPass vault breach, attackers cracked weak/reused master passwords offline and drained over $35M+ in crypto from users who had stored seed phrases inside their cloud vaults.", 100),
            ("Use password managers for website logins, NEVER for crypto recovery seed phrases. Keep seed phrases strictly offline on paper/steel.", True,
             "Safe! Offline-Only Seed Storage",
             "Even reputable cloud password managers can be breached. Seed phrases belong strictly offline.", 0)
        ],
        "Never store crypto seed phrases in cloud password managers. A vault breach lets hackers crack weak master passwords offline."
    ),
    q(
        "P72", "fake_airdrop_drainer",
        "Fake 'Sybil Checker' Tool Before a Major Airdrop",
        "Right before a huge L2 airdrop, a slick community site launches: 'Check if your wallet was flagged as Sybil! Connect wallet & sign to run deep analysis.' Why is this suspicious?",
        [
            ("Connect and sign so I know if I'm eligible!", False,
             "Fake Sybil Checker Drained Your Farming Wallet Right Before TGE!",
             "Checking public on-chain eligibility NEVER requires signing a wallet message or approval. Scammers exploit pre-airdrop anxiety with fake 'Sybil/Eligibility Checkers' that trigger wallet drainers.", 100),
            ("Only check eligibility by pasting your PUBLIC address (read-only, no wallet connection) or waiting for the official announcement.", True,
             "Safe! Read-Only Checking Protects Your Wallet",
             "Never connect or sign anything on a third-party 'checker' site. Public addresses can be checked read-only.", 0)
        ],
        "Checking airdrop or Sybil status only ever needs your public address. Never sign wallet popups on third-party checker sites."
    ),
    q(
        "P73", "fake_airdrop_drainer",
        "Fake 'Snapshot Governance Vote / Bribe Claim' Link",
        "You hold a governance token and receive a notification about a '10,000 USDC Voter Bribe' on a lookalike `snapshot-vote[.]org` domain. Clicking 'Vote & Claim' pops up an `increaseAllowance` transaction instead of an off-chain Snapshot signature. What's wrong?",
        [
            ("Approve it so my vote counts and I get the bribe!", False,
             "Fake Snapshot Site Tricked You Into an On-Chain Token Approval Drain!",
             "Real Snapshot.org voting uses gasless off-chain EIP-712 signatures and NEVER asks for `approve`, `increaseAllowance`, or token transfers.", 100),
            ("Reject immediately: real Snapshot voting never requests token approvals or on-chain transfers.", True,
             "Safe! You Caught a Governance Phishing Trap",
             "Bookmark `snapshot.org` and reject any 'vote' that requests token spending permissions.", 0)
        ],
        "Off-chain governance votes (like Snapshot) never require token approvals or on-chain transfers."
    ),
    q(
        "P74", "wrong_network_address_error",
        "Fake 'Reset USDT Approval' Phishing After an Approval Revert",
        "You try to update your USDT approval on Ethereum and get a revert (because USDT requires resetting allowance to `0` first). You Google 'USDT approval error fix' and click a blog linking to a 'USDT Approval Reset Tool.' What happens?",
        [
            ("Connect my wallet to the tool so it fixes the USDT error automatically.", False,
             "Fake 'Reset Tool' Approved the Scammer's Spender Instead of Zero!",
             "Scammers run SEO-poisoned 'troubleshooting tools' for real crypto errors (like USDT's zero-reset quirk or stuck nonces) that secretly prompt you to approve the attacker's address.", 100),
            ("Only reset/revoke allowances directly on official `revoke.cash` or Etherscan's Token Approval Checker.", True,
             "Safe! Trusted Tools Only",
             "Never connect your wallet to random 'error fixer' websites found via Google search.", 0)
        ],
        "Never connect your wallet to random 'error fixer' websites from search results. Use `revoke.cash` or Etherscan directly."
    ),
    q(
        "P75", "cex_hack_custody_failure",
        "Ignoring Crypto-to-Crypto Tax Liabilities During a Bull-to-Bear Reversal",
        "In November you swap $10,000 of ETH into $200,000 of an altcoin (triggering $190,000 in realized taxable capital gains in many jurisdictions), never set aside cash for taxes, and hold the altcoin as it crashes -90% to $20,000 the next spring. What happens?",
        [
            ("Since I never cashed out to USD bank fiat, I owe $0 in taxes!", False,
             "You Owe ~$50,000+ in Taxes With Only $20,000 Left in Your Portfolio!",
             "In the US, UK, EU, and many countries, crypto-to-crypto swaps are taxable events at the time of the trade. Realizing huge gains in Q4 and losing them in Q1 of the NEXT tax year can leave you owing more in taxes than your entire remaining portfolio!", 80),
            ("Track realized gains across crypto-to-crypto swaps and set aside estimated tax reserves in fiat/stablecoins before year-end.", True,
             "Safe! Real-World Financial Survival",
             "Many experienced crypto traders survive every hack only to get wiped out by unplanned year-end tax liabilities.", 0)
        ],
        "In many jurisdictions, crypto-to-crypto swaps are taxable events. Set aside tax reserves when locking in big gains before year-end."
    ),
]

assert len(PRO_SCENARIOS) == 75, f"Expected 75 scenarios, got {len(PRO_SCENARIOS)}"

# Enrich with real-world dataset stats
enriched_pro = []
for item in PRO_SCENARIOS:
    cat = taxonomy.get(item["reason_category"], {})
    copy_item = dict(item)
    copy_item["reason_title"] = cat.get("title", item["reason_category"])
    copy_item["real_world_stats"] = {
        "documented_incidents_in_dataset": cat.get("incident_count", 0),
        "documented_loss_usd": cat.get("total_documented_loss_usd", 0),
        "real_examples": cat.get("notable_real_examples", [])[:3]
    }
    enriched_pro.append(copy_item)

pro_out = os.path.join(OUT_DIR, "pro_quiz_bank.json")
with open(pro_out, "w", encoding="utf-8") as f:
    json.dump(enriched_pro, f, ensure_ascii=False, indent=2)

print(f"Successfully generated {len(enriched_pro)} genuine Pro scenarios in {pro_out}")
