import csv
import datetime
import json
import os
import re
from collections import Counter, defaultdict

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "raw_data")
OUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Master Taxonomy of 16 Reasons People Lose Money in Crypto
# ---------------------------------------------------------------------------
TAXONOMY_META = {
    "fake_wallet_phishing": {
        "title": "Fake Wallet & Seed Phrase Phishing",
        "target_audience": "Individual User",
        "severity": "Critical",
        "short_summary": "Scammers create lookalike wallet websites (fake MetaMask, MyEtherWallet, Ledger, Trust Wallet) and trick users into typing their 12- or 24-word recovery seed phrase.",
        "what_not_to_do": [
            "Never type your 12- or 24-word seed phrase into any website, form, or popup.",
            "Never click sponsored Google ads to download or open a crypto wallet.",
            "Never enter your seed phrase to 'verify', 'sync', 'rectify', or 'unlock' your wallet."
        ],
        "what_to_do_instead": [
            "Bookmark official wallet URLs and double-check every character of the domain.",
            "Only ever enter a seed phrase directly into a genuine hardware wallet or official wallet app during device recovery.",
            "Use a hardware wallet so private keys never touch your browser."
        ],
        "what_happens_if_wrong": "The moment you submit your seed phrase on the fake site, an automated sweeper bot imports your wallet and drains 100% of your ETH, tokens, and NFTs within seconds. Even worse, the bot stays attached to that wallet forever, any future funds sent there are stolen automatically."
    },
    "trust_trading_giveaway": {
        "title": "Fake Giveaways & 'Send 1, Get 2' Scams",
        "target_audience": "Individual User",
        "severity": "Critical",
        "short_summary": "Scammers impersonate celebrities, founders, or exchanges promising to double any crypto you send ('send 0.5 ETH, receive 1 ETH back') or offering fake trust-trading profits.",
        "what_not_to_do": [
            "Never send crypto to an unknown address expecting more crypto back.",
            "Never trust livestreams on YouTube/X claiming Vitalik, Elon Musk, or an exchange is running a 2x giveaway."
        ],
        "what_to_do_instead": [
            "Remember the golden rule: legitimate giveaways NEVER ask you to send crypto first.",
            "Verify promotions only through official verified websites and announcement channels."
        ],
        "what_happens_if_wrong": "Your transaction is confirmed permanently on the blockchain and goes straight into the scammer's wallet. Nothing is ever sent back, and because crypto transactions are irreversible, no bank or exchange can refund your money."
    },
    "fake_exchange_investment": {
        "title": "Fake Exchanges, Pig Butchering & Guaranteed-Return Scams",
        "target_audience": "Individual User",
        "severity": "Critical",
        "short_summary": "Fraudulent trading platforms, fake ICOs, and 'pig butchering' romance/mentor scams show fake profits on a rigged dashboard, then lock withdrawals and demand 'taxes' or 'fees'.",
        "what_not_to_do": [
            "Never deposit funds onto an unfamiliar exchange recommended by a stranger from WhatsApp, Telegram, or a dating app.",
            "Never pay 'withdrawal taxes', 'unlock fees', or 'verification deposits' to release frozen profits.",
            "Never trust guaranteed high daily/weekly returns."
        ],
        "what_to_do_instead": [
            "Stick to well-known, regulated exchanges with verifiable liquidity and public track records.",
            "Test withdrawing a small amount before ever depositing larger funds.",
            "Search the platform name + 'scam' and check official regulator warning lists."
        ],
        "what_happens_if_wrong": "The profits shown on screen are completely fake numbers edited by scammers. When you try to withdraw, your account is frozen and they demand 15-30% 'tax' deposits, stealing both your original deposit and any extra fees you pay."
    },
    "fake_airdrop_drainer": {
        "title": "Fake Airdrops & Malicious Wallet Approvals (Drainers)",
        "target_audience": "Individual User",
        "severity": "Critical",
        "short_summary": "Scam websites promise free airdrops or NFT mints, then prompt you to sign a malicious 'Approve', 'setApprovalForAll', or 'Permit' signature that lets a drainer contract empty your wallet.",
        "what_not_to_do": [
            "Never connect your main wallet to random 'Claim Free Airdrop' links from X replies, Discord, or unknown tokens in your wallet.",
            "Never blind-sign a wallet popup you don't understand (especially Permit, setApprovalForAll, or unlimited token approvals)."
        ],
        "what_to_do_instead": [
            "Use a wallet transaction simulator (like Rabby, Pocket Universe, or Blowfish) to preview what leaves your wallet before signing.",
            "Keep long-term holdings in a cold wallet that never connects to DeFi/mint sites; use a separate burner wallet for airdrops.",
            "Regularly revoke old token approvals using revoke.cash."
        ],
        "what_happens_if_wrong": "Signing the malicious approval gives the attacker's smart contract legal permission on-chain to transfer all your approved tokens and NFTs out of your wallet, without needing your seed phrase or another confirmation."
    },
    "impersonation_social_engineering": {
        "title": "Fake Support DMs & Social Engineering",
        "target_audience": "Individual User",
        "severity": "Critical",
        "short_summary": "Scammers pose as wallet support, Discord mods, recruiters, or friends to trick victims into sharing screen access, seed phrases, or signing malicious transactions.",
        "what_not_to_do": [
            "Never trust anyone who DMs you first on Discord, Telegram, Reddit, or X offering 'tech support'.",
            "Never share your screen while your wallet or seed phrase is open.",
            "Never rush into a transaction because someone creates artificial urgency."
        ],
        "what_to_do_instead": [
            "Turn off DMs from non-friends on Discord and Telegram.",
            "Only use official in-app support tickets from verified websites.",
            "Verify urgent requests from friends/colleagues via a second independent channel (phone/video call)."
        ],
        "what_happens_if_wrong": "The fake 'support agent' guides you onto a phishing page or screen-share session, captures your recovery phrase or tricks you into transferring funds to a 'safe validation wallet', which is actually the scammer's wallet."
    },
    "malware_infostealer": {
        "title": "Crypto Malware, Fake Apps & Clipboard Hijackers",
        "target_audience": "Individual User",
        "severity": "Critical",
        "short_summary": "Trojanized downloads (fake wallet apps, cracked software, fake Zoom/job-test scripts) steal browser wallet files, keystrokes, or silently swap copied wallet addresses in your clipboard.",
        "what_not_to_do": [
            "Never download crypto wallets from unofficial links, Telegram files, or sketchy app-store clones.",
            "Never run cracked software, pirated games, or unknown scripts/code from 'job interviews' on a computer that holds crypto.",
            "Never paste a wallet address and hit Send without checking the characters."
        ],
        "what_to_do_instead": [
            "Download wallet apps only via links from the official project website and verify publisher names.",
            "Always check the first 6 and last 6 characters of a pasted wallet address before sending.",
            "Use a hardware wallet so even a malware-infected PC cannot sign transactions without physical button confirmation."
        ],
        "what_happens_if_wrong": "Infostealer malware silently extracts your browser's encrypted wallet vault and passwords, or clipboard malware swaps your friend's address for the hacker's address the instant you hit Paste, sending your money straight to the attacker."
    },
    "rug_pull_exit_scam": {
        "title": "Rug Pulls, Admin Drains & Exit Scams",
        "target_audience": "DeFi / Token Investor",
        "severity": "High",
        "short_summary": "Dishonest project founders hype a new token or DeFi protocol, collect investor deposits, and then use admin backdoors or unlocked liquidity to drain all funds and disappear.",
        "what_not_to_do": [
            "Never ape significant money into anonymous, unaudited new tokens promising 10,000% APY.",
            "Never invest in a project where a single founder wallet controls liquidity or can pause/drain contracts without a timelock."
        ],
        "what_to_do_instead": [
            "Check if liquidity is locked, contract ownership is renounced or behind a multi-sig + timelock, and whether reputable audits exist.",
            "Never risk more than you can afford to lose on new, unproven tokens."
        ],
        "what_happens_if_wrong": "The developers pull all ETH/USDC out of the liquidity pool or mint billions of tokens and dump them. The token price crashes 99.9% in seconds, leaving you holding worthless coins nobody will buy."
    },
    "cex_hack_custody_failure": {
        "title": "Centralized Exchange (CEX) Hacks & Custody Collapse",
        "target_audience": "Exchange User",
        "severity": "High",
        "short_summary": "When you leave crypto on a centralized exchange or lending platform, you don't hold the private keys. If the exchange is hacked or goes bankrupt, customer funds can be frozen or lost.",
        "what_not_to_do": [
            "Never store your entire life savings long-term on a centralized exchange or high-yield CeFi lender.",
            "Never reuse passwords or skip 2FA on exchange accounts."
        ],
        "what_to_do_instead": [
            "Move long-term holdings to self-custody (hardware wallet) - 'Not your keys, not your coins'.",
            "Use an authenticator app or hardware security key (not SMS) for exchange 2FA, and enable withdrawal address whitelisting."
        ],
        "what_happens_if_wrong": "If the exchange is hacked or insolvent, withdrawals are frozen immediately. You become an unsecured creditor in bankruptcy court and may wait years to recover only a fraction of your funds, or lose everything."
    },
    "private_key_seed_leak": {
        "title": "Private Key / Seed Phrase Compromise & Unsafe Storage",
        "target_audience": "Individual User & Project",
        "severity": "Critical",
        "short_summary": "Storing seed phrases or private keys in cloud notes, screenshots, email, GitHub repos, or compromised servers exposes them to hackers who drain the wallet silently.",
        "what_not_to_do": [
            "Never take a photo/screenshot of your seed phrase or save it in Google Drive, iCloud, Notion, Notes, or email.",
            "Never paste private keys into code repositories, AI chats, or online tools."
        ],
        "what_to_do_instead": [
            "Write your seed phrase offline on paper or stamp it onto fire/water-resistant metal.",
            "Store backups in separate physically secure locations and never let a camera see them."
        ],
        "what_happens_if_wrong": "If your cloud account, phone photo library, or computer is ever breached, automated bots scan for 12/24-word lists and private keys and empty your wallet while you sleep."
    },
    "smart_contract_exploit": {
        "title": "Smart Contract Bugs & DeFi Protocol Exploits",
        "target_audience": "DeFi User",
        "severity": "High",
        "short_summary": "Bugs in a DeFi protocol's code (reentrancy, flawed math, broken access control, input validation errors) allow hackers to drain pooled user funds from the smart contract.",
        "what_not_to_do": [
            "Never put all your crypto into a single DeFi protocol, especially a brand-new or unaudited fork.",
            "Never assume 'audited' means 100% unhackable."
        ],
        "what_to_do_instead": [
            "Diversify across battle-tested protocols with long track records, multiple audits, and active bug bounties.",
            "Only deposit into DeFi what you can afford to lose to smart contract risk."
        ],
        "what_happens_if_wrong": "An attacker exploits a bug in the protocol's smart contract and drains the liquidity pool in a single transaction. Even though your own wallet wasn't hacked, the funds you deposited into that protocol are gone."
    },
    "oracle_price_manipulation": {
        "title": "Flash Loan & Oracle Price Manipulation",
        "target_audience": "DeFi User",
        "severity": "High",
        "short_summary": "Hackers use massive uncollateralized flash loans to distort thin token prices on a DEX, tricking poorly designed lending/vault protocols into letting them borrow or withdraw far more than they deposited.",
        "what_not_to_do": [
            "Never deposit large funds into obscure lending protocols or yield vaults that use low-liquidity tokens as collateral."
        ],
        "what_to_do_instead": [
            "Prefer established DeFi lending platforms that use decentralized, manipulation-resistant price oracles (like Chainlink) and strict collateral caps."
        ],
        "what_happens_if_wrong": "In a single 12-second block, an attacker manipulates a token's price, drains all real collateral (ETH/USDC) out of the lending pool, and leaves depositors stuck with bad debt they cannot withdraw."
    },
    "bridge_cross_chain_hack": {
        "title": "Cross-Chain Bridge Hacks",
        "target_audience": "DeFi User",
        "severity": "High",
        "short_summary": "Cross-chain bridges hold huge locked treasuries to mint wrapped assets on another chain, making them prime targets for forged proofs, validator key leaks, and massive exploits.",
        "what_not_to_do": [
            "Never hold large amounts of obscure bridged/wrapped tokens long-term when native assets are available.",
            "Never use sketchy, unaudited third-party bridges just to save $1 in fees."
        ],
        "what_to_do_instead": [
            "Use official canonical bridges or battle-tested liquidity bridges, and hold native assets whenever possible."
        ],
        "what_happens_if_wrong": "If the bridge backing your wrapped tokens is drained, the wrapped tokens you hold on the destination chain lose their 1:1 backing and can crash to near zero overnight."
    },
    "frontend_dns_hijack": {
        "title": "Website / DNS Hijacks & Compromised Frontends",
        "target_audience": "Individual & DeFi User",
        "severity": "High",
        "short_summary": "Hackers compromise a legitimate project's website, DNS, or hosting so the real URL suddenly serves a wallet-draining popup to unsuspecting users.",
        "what_not_to_do": [
            "Never blindly sign a transaction just because the URL looks correct, even real websites can get hijacked.",
            "Never approve an unexpected 'Claim' or 'Upgrade' popup on a site you normally use."
        ],
        "what_to_do_instead": [
            "Always read the exact contract address and token transfer simulation in your wallet before clicking Confirm.",
            "Check official Discord/X announcements if a trusted site suddenly asks for unusual wallet permissions."
        ],
        "what_happens_if_wrong": "Even though you visited the real bookmark, the hijacked website swaps the normal swap button for a drainer transaction. Clicking Confirm sends your wallet balance straight to the hacker."
    },
    "malicious_token_honeypot": {
        "title": "Honeypot Tokens & Malicious Smart Contracts",
        "target_audience": "Individual & DeFi User",
        "severity": "High",
        "short_summary": "Scammers deploy deceptive tokens with hidden code that lets anyone buy the token, but blocks everyone except the scammer from selling, or imposes a 99% sell tax.",
        "what_not_to_do": [
            "Never buy a random hype meme coin without checking its contract code and sellability first.",
            "Never interact with random unsolicited tokens that mysteriously appear in your wallet."
        ],
        "what_to_do_instead": [
            "Run unknown token contracts through a honeypot checker (like Token Sniffer, GoPlus, or Honeypot.is) before buying.",
            "Ignore and hide random unsolicited airdrop tokens in your wallet."
        ],
        "what_happens_if_wrong": "You buy the token and watch the chart skyrocket, only to discover your 'Sell' transaction always fails with an error. Your money is permanently trapped inside the scammer's contract."
    },
    "wrong_network_address_error": {
        "title": "Wrong Network, Typo, Missing Memo/Tag & Address Poisoning",
        "target_audience": "Individual User",
        "severity": "High",
        "short_summary": "User-side transfer mistakes: sending tokens on an unsupported blockchain network, omitting a required exchange Memo/Tag, or copying a scammer's lookalike address from transaction history ('address poisoning').",
        "what_not_to_do": [
            "Never copy-paste recipient addresses from your wallet's recent transaction history (scammers send $0 dusting transactions from lookalike addresses).",
            "Never send a large transfer without sending a small test transaction first.",
            "Never skip the Memo/Destination Tag when depositing XRP, XLM, TON, or ATOM to an exchange."
        ],
        "what_to_do_instead": [
            "Use your wallet's Address Book for frequent addresses and verify the ENTIRE address (not just first/last 4 characters).",
            "Always verify that the sending network and receiving network match exactly.",
            "Send a small test amount first for any large transfer."
        ],
        "what_happens_if_wrong": "Your crypto is sent irreversibly to the wrong chain, an unrecoverable burn address, or an address-poisoning scammer's wallet. Unlike bank transfers, there is no 'Undo' button."
    },
    "governance_market_manipulation": {
        "title": "DAO Governance Attacks & Market Manipulation",
        "target_audience": "DeFi / Token Investor",
        "severity": "Medium",
        "short_summary": "Attackers borrow or accumulate enough governance tokens to pass a malicious proposal that drains a DAO treasury, or manipulate thin markets to liquidate traders.",
        "what_not_to_do": [
            "Never ignore governance security (timelocks, quorum) when depositing into a DAO-controlled protocol.",
            "Never use high leverage on illiquid tokens prone to sudden wicks and manipulation."
        ],
        "what_to_do_instead": [
            "Favor protocols with governance timelocks and emergency guardians that give users time to exit.",
            "Avoid high-leverage trading, especially on low-cap tokens."
        ],
        "what_happens_if_wrong": "A malicious proposal passes instantly and drains the protocol treasury, or a sudden manipulated price spike liquidates your leveraged position to $0 in seconds."
    }
}

# ---------------------------------------------------------------------------
# 2. Mapping Helpers
# ---------------------------------------------------------------------------
def map_defillama_reason(rec):
    cls = (rec.get("classification") or "").lower()
    tech = (rec.get("technique") or "").lower()
    tgt = (rec.get("targetType") or "").lower()
    desc = (rec.get("description") or "").lower()
    bridge = bool(rec.get("bridgeHack"))

    if bridge or "bridge" in cls or "cross-chain" in cls:
        return "bridge_cross_chain_hack"
    if "rugpull" in cls or "rug pull" in tech or "admin drain" in tech or "exit scam" in tech:
        return "rug_pull_exit_scam"
    if "phishing" in tech:
        return "fake_wallet_phishing"
    if "token approval" in tech or "approval" in tech:
        return "fake_airdrop_drainer"
    if "social engineering" in cls or "social engineering" in tech:
        return "impersonation_social_engineering"
    if "frontend" in cls or "dns" in tech or "hijack" in tech or "supply chain" in tech:
        return "frontend_dns_hijack"
    if "oracle" in cls or "price manipulation" in tech or "flash loan" in tech:
        return "oracle_price_manipulation"
    if "governance" in cls or "market manipulation" in cls:
        return "governance_market_manipulation"
    if "cex" in tgt:
        return "cex_hack_custody_failure"
    if "key compromise" in cls or "private key" in tech or "key leaked" in tech or "hot wallet" in tech:
        return "private_key_seed_leak"
    if "malware" in tech or "malware" in desc:
        return "malware_infostealer"
    return "smart_contract_exploit"


def map_cryptoscamdb_reason(category, subcategory, desc, name):
    cat = (category or "").strip("'\"").lower()
    sub = (subcategory or "").strip("'\"").lower()
    txt = f"{cat} {sub} {(desc or '').lower()} {(name or '').lower()}"

    if cat == "malware" or "malware" in txt or "trojan" in txt or "virus" in txt or "stealer" in txt:
        return "malware_infostealer"
    if "trust-trading" in sub or "giveaway" in txt or "double" in txt or "elon" in txt or "vitalik" in txt:
        return "trust_trading_giveaway"
    if "airdrop" in txt or "mint" in txt or "claim" in txt or "drainer" in txt or "nft" in txt or "moonbirds" in sub:
        return "fake_airdrop_drainer"
    if "investment" in txt or "ico" in txt or "ponzi" in txt or "hyip" in txt or "mining" in txt or "cloud" in txt or "trading" in txt or "forex" in txt or "binary" in txt:
        return "fake_exchange_investment"
    if "telegram" in sub or "discord" in txt or "support" in txt or "helpdesk" in txt or "impersonat" in txt:
        return "impersonation_social_engineering"
    if any(w in sub for w in ["wallet", "metamask", "ledger", "trezor", "electrum", "myetherwallet", "mew", "trust", "phantom", "exodus", "blockchain"]):
        return "fake_wallet_phishing"
    if any(w in sub for w in ["exchange", "binance", "coinbase", "kraken", "bittrex", "idex", "hitbtc", "paxful", "kucoin", "poloniex", "uniswap", "etherdelta"]):
        return "fake_exchange_investment" if cat == "scamming" else "fake_wallet_phishing"
    if cat == "phishing":
        return "fake_wallet_phishing"
    return "fake_exchange_investment"


def map_forta_contract_reason(tag, label, notes):
    txt = f"{tag} {label} {notes}".lower()
    if "phish" in txt or "drainer" in txt or "inferno" in txt or "pink" in txt or "monkey" in txt:
        return "fake_airdrop_drainer"
    if "rug" in txt or "scam" in txt or "honeypot" in txt or "fake" in txt:
        return "malicious_token_honeypot"
    if "bridge" in txt or "multichain" in txt or "nomad" in txt or "ronin" in txt or "wormhole" in txt:
        return "bridge_cross_chain_hack"
    return "smart_contract_exploit"


# ---------------------------------------------------------------------------
# 3. Parse All 4 Raw Datasets
# ---------------------------------------------------------------------------
records = []
rec_id = 1

# A) DeFiLlama Hacks
dl_path = os.path.join(RAW_DIR, "defillama_hacks.json")
with open(dl_path, encoding="utf-8") as f:
    dl_data = json.load(f)

for item in dl_data:
    ts = item.get("date")
    date_str = ""
    if isinstance(ts, (int, float)) and ts > 0:
        try:
            date_str = datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc).strftime("%Y-%m-%d")
        except Exception:
            date_str = ""
    reason_cat = map_defillama_reason(item)
    chains = item.get("chain") or []
    chain_str = ", ".join(chains) if isinstance(chains, list) else str(chains)
    cls = item.get("classification") or "Unknown"
    tech = item.get("technique") or "Unknown"
    amount = item.get("amount")
    try:
        amount = float(amount) if amount is not None else None
    except Exception:
        amount = None

    why = f"{cls} - {tech}" if tech and tech != "Unknown" else cls
    records.append({
        "id": f"DL-{rec_id:05d}",
        "source": "defillama_hacks",
        "incident_name": item.get("name") or "Unknown Incident",
        "date": date_str,
        "amount_lost_usd": amount,
        "chain": chain_str,
        "target_type": item.get("targetType") or "DeFi Protocol",
        "raw_category": cls,
        "raw_technique": tech,
        "reason_category": reason_cat,
        "reason_title": TAXONOMY_META[reason_cat]["title"],
        "why_money_was_lost": why,
        "description": (item.get("description") or "").strip(),
        "indicator": item.get("source") or ""
    })
    rec_id += 1

# B) CryptoScamDB URLs YAML (fast line-based parser so no external YAML package needed)
csdb_path = os.path.join(RAW_DIR, "cryptoscamdb_urls.yaml")
with open(csdb_path, encoding="utf-8", errors="replace") as f:
    raw_yaml = f.read()

chunks = re.split(r"\n- name:\s*", raw_yaml)
csdb_count = 0
for idx, chunk in enumerate(chunks):
    if idx == 0:
        if "- name:" in chunk:
            chunk = chunk.split("- name:", 1)[1].strip()
        else:
            continue
    lines = chunk.splitlines()
    if not lines:
        continue
    name = lines[0].strip().strip("'\"")
    if not name:
        continue
    fields = {}
    for line in lines[1:]:
        m = re.match(r"^\s{2}([a-zA-Z0-9_]+):\s*(.*)$", line)
        if m:
            k, v = m.group(1), m.group(2).strip().strip("'\"")
            fields[k] = v
    cat = fields.get("category", "Scamming")
    sub = fields.get("subcategory", "General")
    desc = fields.get("description", "")
    url = fields.get("url", name)
    reason_cat = map_cryptoscamdb_reason(cat, sub, desc, name)
    why = f"{cat} targeting {sub}" if sub else cat
    if desc:
        why_full = f"{why}: {desc}"
    else:
        why_full = f"{why} - malicious lookalike/scam site ({name})"

    records.append({
        "id": f"CSDB-{csdb_count+1:05d}",
        "source": "cryptoscamdb",
        "incident_name": name,
        "date": "",
        "amount_lost_usd": None,
        "chain": "Multi-chain",
        "target_type": "Individual User",
        "raw_category": cat,
        "raw_technique": sub,
        "reason_category": reason_cat,
        "reason_title": TAXONOMY_META[reason_cat]["title"],
        "why_money_was_lost": why_full[:300],
        "description": desc,
        "indicator": url
    })
    csdb_count += 1

# C) Forta Phishing Scams (Ethereum)
forta_phish_path = os.path.join(RAW_DIR, "forta_phishing_eth.csv")
with open(forta_phish_path, encoding="utf-8", errors="replace") as f:
    reader = csv.DictReader(f)
    for i, row in enumerate(reader, 1):
        addr = row.get("address", "").strip()
        tag = row.get("etherscan_tag", "").strip() or "Phishing/Hack Address"
        lbl = row.get("etherscan_labels", "").strip() or "phish-hack"
        is_c = row.get("is_contract", "").strip().lower() == "true"
        reason_cat = "fake_airdrop_drainer" if is_c else "fake_wallet_phishing"
        records.append({
            "id": f"FPH-{i:05d}",
            "source": "forta_phishing",
            "incident_name": tag,
            "date": "",
            "amount_lost_usd": None,
            "chain": "Ethereum",
            "target_type": "Individual User",
            "raw_category": lbl,
            "raw_technique": "Phishing Contract Drainer" if is_c else "Phishing / Hack Attacker Wallet",
            "reason_category": reason_cat,
            "reason_title": TAXONOMY_META[reason_cat]["title"],
            "why_money_was_lost": f"On-chain labeled {lbl} ({tag}): victim tricked into sending funds or approving malicious {'contract' if is_c else 'wallet'}.",
            "description": f"Etherscan/Forta labeled malicious {'contract' if is_c else 'address'}: {tag} ({lbl})",
            "indicator": addr
        })

# D) Forta Malicious Smart Contracts (Ethereum)
forta_mal_path = os.path.join(RAW_DIR, "forta_malicious_eth.csv")
with open(forta_mal_path, encoding="utf-8", errors="replace") as f:
    reader = csv.DictReader(f)
    for i, row in enumerate(reader, 1):
        addr = row.get("contract_address", "").strip()
        tag = row.get("contract_tag", "").strip() or "Malicious Contract"
        lbl = row.get("contract_creator_etherscan_label", "").strip() or "exploit"
        notes = row.get("notes", "").strip()
        reason_cat = map_forta_contract_reason(tag, lbl, notes)
        records.append({
            "id": f"FMC-{i:05d}",
            "source": "forta_malicious_contracts",
            "incident_name": tag,
            "date": "",
            "amount_lost_usd": None,
            "chain": "Ethereum",
            "target_type": "Smart Contract / DeFi",
            "raw_category": lbl,
            "raw_technique": "Malicious Smart Contract",
            "reason_category": reason_cat,
            "reason_title": TAXONOMY_META[reason_cat]["title"],
            "why_money_was_lost": notes if notes else f"Malicious smart contract ({tag}) associated with {lbl}.",
            "description": notes or f"Forta labeled malicious contract: {tag}",
            "indicator": addr
        })

# ---------------------------------------------------------------------------
# 4. Aggregate Statistics & Enrich Taxonomy
# ---------------------------------------------------------------------------
by_reason = defaultdict(list)
by_source = Counter()
total_usd = 0.0

for r in records:
    by_reason[r["reason_category"]].append(r)
    by_source[r["source"]] += 1
    if r["amount_lost_usd"]:
        total_usd += r["amount_lost_usd"]

taxonomy_output = []
for cat_id, meta in TAXONOMY_META.items():
    cat_recs = by_reason.get(cat_id, [])
    cat_usd = sum(r["amount_lost_usd"] for r in cat_recs if r["amount_lost_usd"])
    # Pick top notable examples (preferring DefiLlama with dollar amounts, then descriptive CryptoScamDB)
    priced = sorted([r for r in cat_recs if r["amount_lost_usd"]], key=lambda x: x["amount_lost_usd"], reverse=True)
    examples = []
    for r in priced[:5]:
        examples.append({
            "incident_name": r["incident_name"],
            "date": r["date"],
            "amount_lost_usd": r["amount_lost_usd"],
            "chain": r["chain"],
            "why_money_was_lost": r["why_money_was_lost"],
            "description": r["description"][:350]
        })
    if len(examples) < 5:
        desc_recs = [r for r in cat_recs if not r["amount_lost_usd"] and r["description"]]
        for r in desc_recs[: 5 - len(examples)]:
            examples.append({
                "incident_name": r["incident_name"],
                "date": r["date"],
                "amount_lost_usd": None,
                "chain": r["chain"],
                "why_money_was_lost": r["why_money_was_lost"],
                "description": r["description"][:250]
            })

    entry = dict(meta)
    entry["id"] = cat_id
    entry["incident_count"] = len(cat_recs)
    entry["total_documented_loss_usd"] = round(cat_usd, 2)
    entry["notable_real_examples"] = examples
    taxonomy_output.append(entry)

taxonomy_output.sort(key=lambda x: x["incident_count"], reverse=True)

# ---------------------------------------------------------------------------
# 5. Write Outputs (JSON, CSV, Taxonomy, Summary)
# ---------------------------------------------------------------------------
json_out = os.path.join(OUT_DIR, "crypto_losses_dataset.json")
with open(json_out, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

csv_out = os.path.join(OUT_DIR, "crypto_losses_dataset.csv")
fieldnames = [
    "id", "source", "incident_name", "date", "amount_lost_usd", "chain",
    "target_type", "raw_category", "raw_technique", "reason_category",
    "reason_title", "why_money_was_lost", "description", "indicator"
]
with open(csv_out, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(records)

tax_out = os.path.join(OUT_DIR, "loss_reasons_taxonomy.json")
with open(tax_out, "w", encoding="utf-8") as f:
    json.dump(taxonomy_output, f, ensure_ascii=False, indent=2)

summary = {
    "total_records": len(records),
    "total_documented_loss_usd": round(total_usd, 2),
    "by_source": dict(by_source),
    "by_reason": [
        {
            "id": t["id"],
            "title": t["title"],
            "incident_count": t["incident_count"],
            "total_documented_loss_usd": t["total_documented_loss_usd"]
        }
        for t in taxonomy_output
    ]
}
sum_out = os.path.join(OUT_DIR, "summary_report.json")
with open(sum_out, "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)

print(f"DONE! Total records: {len(records):,}")
print(f"Total documented USD losses (DefiLlama): ${total_usd:,.0f}")
print("By source:", dict(by_source))
print("\nBreakdown by Reason Category:")
for t in taxonomy_output:
    print(f"  - {t['id']:32s} | {t['incident_count']:6,} incidents | ${t['total_documented_loss_usd']:15,.0f}")
