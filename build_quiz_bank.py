import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "output")

with open(os.path.join(OUT_DIR, "loss_reasons_taxonomy.json"), encoding="utf-8") as f:
    taxonomy = {item["id"]: item for item in json.load(f)}

QUIZ_SCENARIOS = [
    {
        "id": "Q01",
        "reason_category": "fake_wallet_phishing",
        "difficulty": "beginner",
        "scenario_title": "The 'Wallet Sync Required' Popup",
        "scenario_prompt": "You search Google for 'MetaMask login' and click the top Sponsored link. The page says: 'Your wallet needs to be resynced after an upgrade. Enter your 12-word Secret Recovery Phrase to continue.' What do you do?",
        "options": [
            {
                "id": "A",
                "text": "Enter my 12-word recovery phrase so my wallet stays synced and safe.",
                "is_correct": False,
                "consequence_title": "100% of Your Wallet Is Drained in Under 10 Seconds",
                "what_happens_to_you": "The top Google result was a paid phishing ad on a lookalike domain (e.g. metamask-sync[.]com). The instant you click Submit, an automated sweeper bot imports your seed phrase and transfers all your ETH, USDT, and NFTs to the scammer's address. Worse, the bot permanently watches that wallet, any future deposit you send there will also be stolen automatically.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Close the tab immediately, no legitimate wallet website ever asks for your seed phrase to 'sync'.",
                "is_correct": True,
                "consequence_title": "Safe! You Dodged the #1 Crypto Scam",
                "what_happens_to_you": "Your funds remain untouched. Legitimate browser wallets are extensions or apps you open directly, you never log into them via a web form or enter your seed phrase to 'sync' or 'verify'.",
                "simulated_loss_percent": 0
            },
            {
                "id": "C",
                "text": "Enter only the first 6 words to test if the site is real.",
                "is_correct": False,
                "consequence_title": "You Just Handed Over Half Your Master Key",
                "what_happens_to_you": "Even a partial seed phrase dramatically reduces the search space for attackers and flags your browser/IP as an active target for follow-up phishing. Never type ANY part of your seed phrase into a website.",
                "simulated_loss_percent": 50
            }
        ],
        "lesson_takeaway": "NEVER type your 12- or 24-word seed phrase into any website, form, or Google ad. Bookmark official sites."
    },
    {
        "id": "Q02",
        "reason_category": "trust_trading_giveaway",
        "difficulty": "beginner",
        "scenario_title": "The 'Send 0.5 ETH, Get 1 ETH Back' Livestream",
        "scenario_prompt": "You see a verified-looking YouTube livestream with 25,000 viewers showing a famous crypto founder announcing a celebration giveaway: 'Send 0.2 to 5 ETH to our verification address and our smart contract automatically sends 2x back!' What do you do?",
        "options": [
            {
                "id": "A",
                "text": "Send 0.2 ETH first to test it, if it works, I'll send more.",
                "is_correct": False,
                "consequence_title": "Your 0.2 ETH Is Gone Forever",
                "what_happens_to_you": "The YouTube channel was hijacked, the viewer count is botted, and the video is an old interview or AI deepfake. Your 0.2 ETH confirms on-chain straight into the scammer's wallet. Nothing is ever sent back, and crypto transactions cannot be reversed.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Ignore and report the stream, no real giveaway ever asks you to send crypto first.",
                "is_correct": True,
                "consequence_title": "Safe! You Spotted a Classic Doubling Scam",
                "what_happens_to_you": "You keep 100% of your ETH. Over 3,400 documented scam sites in our dataset use this exact 'send-to-double' trick.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "If someone says 'send crypto to get more crypto back', it is 100% a scam, every single time."
    },
    {
        "id": "Q03",
        "reason_category": "fake_airdrop_drainer",
        "difficulty": "beginner",
        "scenario_title": "The Surprise 'Claim $2,500 Airdrop' Token",
        "scenario_prompt": "You open your wallet and see a mysterious new token called 'Claim-ARB-Bonus.com' worth '$2,500'. You visit the URL and click 'Claim'. Your wallet pops up asking you to sign a `Permit` / `setApprovalForAll` message. What do you do?",
        "options": [
            {
                "id": "A",
                "text": "Sign the message, it's just a signature with $0 gas fee, so it can't steal my coins.",
                "is_correct": False,
                "consequence_title": "Wallet Drained Without Even Paying Gas!",
                "what_happens_to_you": "Gasless `Permit` and `setApprovalForAll` signatures grant a drainer smart contract full legal permission to spend your USDC, ETH-wrapped tokens, and NFTs. Seconds after you click Sign, the attacker submits the transaction themselves and empties your wallet.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Reject the signature, close the site, and hide the spam token in my wallet.",
                "is_correct": True,
                "consequence_title": "Safe! You Avoided a Wallet Drainer",
                "what_happens_to_you": "Scammers spam thousands of wallets with fake 'voucher' tokens just to lure you to a drainer site. Simply ignoring or hiding the token keeps your wallet completely safe.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "Gasless signatures (`Permit`, `setApprovalForAll`) CAN drain your wallet. Never interact with unsolicited tokens."
    },
    {
        "id": "Q04",
        "reason_category": "impersonation_social_engineering",
        "difficulty": "beginner",
        "scenario_title": "Helpful 'Support Agent' in Your Discord DMs",
        "scenario_prompt": "Your transaction is stuck, so you ask for help in a DeFi project's official Discord. Ten seconds later, 'Admin_Support_Desk' sends you a DM with the project logo and a link to a 'Live Support Ticket Portal' to fix your stuck transaction. What do you do?",
        "options": [
            {
                "id": "A",
                "text": "Click the link and follow their instructions to clear the stuck transaction.",
                "is_correct": False,
                "consequence_title": "Fake Support Stole Your Wallet",
                "what_happens_to_you": "Real admins NEVER DM you first. The 'Ticket Portal' asks you to connect your wallet or enter your seed phrase to 'clear the mempool queue'. Within seconds, your entire balance is swept to the scammer.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Block and report the DM, and only read public replies in the official channel.",
                "is_correct": True,
                "consequence_title": "Safe! You Blocked an Impersonator",
                "what_happens_to_you": "You stay safe. Even better: disable 'Allow direct messages from server members' in Discord privacy settings.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "Admins and support staff will NEVER DM you first on Discord, Telegram, or Reddit."
    },
    {
        "id": "Q05",
        "reason_category": "fake_exchange_investment",
        "difficulty": "beginner",
        "scenario_title": "The '20% Tax Fee' to Withdraw Your Profits",
        "scenario_prompt": "Someone you met online introduced you to a 'VIP crypto arbitrage platform'. You deposited $1,000, and the dashboard now shows $4,800! When you try to withdraw, support says: 'Your account is frozen until you deposit $960 (20%) to pay international crypto withdrawal tax.' What do you do?",
        "options": [
            {
                "id": "A",
                "text": "Pay the $960 tax. I'll still walk away with $3,840 profit!",
                "is_correct": False,
                "consequence_title": "You Lost Both Your $1,000 AND the Extra $960",
                "what_happens_to_you": "This is a classic 'pig butchering' fake exchange. The $4,800 profit never existed, it's just fake numbers typed into a scammer's webpage. After you pay $960, they will invent another 'AML verification fee' or 'liquidity unlock fee' until you run out of money.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Stop sending money immediately, accept the $1,000 is likely lost and report the scam to authorities.",
                "is_correct": True,
                "consequence_title": "Smart Move. You Stopped the Bleeding",
                "what_happens_to_you": "Legitimate exchanges NEVER require you to deposit extra external money to pay taxes or unlock withdrawals. By refusing to pay the fake fee, you saved yourself from losing even more, and also watch out for 'recovery scammers' who later promise to get your money back for a fee.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "Real exchanges never ask for extra deposits to 'unlock' withdrawals or pay 'taxes'. Never chase fake dashboard profits."
    },
    {
        "id": "Q06",
        "reason_category": "wrong_network_address_error",
        "difficulty": "beginner",
        "scenario_title": "Copy-Pasting From Your Transaction History (Address Poisoning)",
        "scenario_prompt": "You want to send $2,000 USDC to your friend again. To save time, you open your wallet's Recent Transactions, check that the first 4 and last 4 characters match your friend's address, copy it, and prepare to send. What's the safest move?",
        "options": [
            {
                "id": "A",
                "text": "Hit Send, the first 4 and last 4 characters match, so it's definitely my friend's address.",
                "is_correct": False,
                "consequence_title": "Hit by Address Poisoning, $2,000 Sent to a Lookalike Attacker!",
                "what_happens_to_you": "A scammer's bot noticed your previous transfer and generated a vanity lookalike address with the EXACT same first 4 and last 4 characters, then sent a $0 'dust' transaction to appear at the top of your history. You just copied the scammer's address and sent them $2,000 permanently.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Never copy from transaction history, get the address from my saved Address Book, verify the middle characters too, and send a $5 test first.",
                "is_correct": True,
                "consequence_title": "Safe! You Defeated Address Poisoning",
                "what_happens_to_you": "By using a saved contact and checking the full address (plus a small test transfer), you ensure your $2,000 arrives safely at your friend's real wallet.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "NEVER copy wallet addresses from transaction history. Scammers plant lookalike addresses with matching first & last characters."
    },
    {
        "id": "Q07",
        "reason_category": "wrong_network_address_error",
        "difficulty": "beginner",
        "scenario_title": "The Missing Memo / Destination Tag",
        "scenario_prompt": "You are depositing XRP (or XLM / TON) from your personal wallet to a centralized exchange like Binance or Coinbase. The exchange deposit screen shows both a Deposit Address AND a numeric Memo/Tag. You're in a hurry. What happens if you skip the Memo?",
        "options": [
            {
                "id": "A",
                "text": "Skip the Memo, the Deposit Address alone is enough for the exchange to know it's my account.",
                "is_correct": False,
                "consequence_title": "Your Funds Are Stuck in the Exchange's Shared Pool",
                "what_happens_to_you": "Exchanges use ONE shared deposit address for millions of users on networks like XRP, XLM, ATOM, and TON. The Memo/Tag is the only thing that identifies YOUR account. Your coins won't be credited automatically, you may face weeks of support tickets, recovery fees, or permanent loss.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Copy BOTH the Deposit Address and the exact Memo/Tag, and test with a tiny amount first.",
                "is_correct": True,
                "consequence_title": "Safe! Credited Smoothly",
                "what_happens_to_you": "Your deposit arrives in your exchange account within seconds with zero stress.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "Always include the Memo/Destination Tag when required, and always match the exact blockchain network."
    },
    {
        "id": "Q08",
        "reason_category": "private_key_seed_leak",
        "difficulty": "beginner",
        "scenario_title": "Where Should You Back Up Your Seed Phrase?",
        "scenario_prompt": "You just created your first self-custody wallet with $3,000 of crypto. You want to make sure you never lose your 12-word recovery phrase. Which backup method is safe?",
        "options": [
            {
                "id": "A",
                "text": "Take a photo of it on my phone so it backs up automatically to iCloud / Google Photos.",
                "is_correct": False,
                "consequence_title": "Cloud Sync & OCR Bots Can Drain Your Wallet",
                "what_happens_to_you": "If your cloud account, email, or phone is ever compromised, or if a malicious app gets photo-library access, automated OCR scripts scan images for 12/24-word BIP-39 phrases and empty your wallet while you sleep.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Write it offline on paper (or stamp it on steel) and store it securely away from cameras and the internet.",
                "is_correct": True,
                "consequence_title": "Safe! True Cold Backup",
                "what_happens_to_you": "Because your seed phrase never touched a camera, cloud drive, or internet-connected app, remote hackers cannot steal it.",
                "simulated_loss_percent": 0
            },
            {
                "id": "C",
                "text": "Email it to myself in a draft folder with a disguised subject line.",
                "is_correct": False,
                "consequence_title": "Email Drafts Are Prime Targets for Account Takeovers",
                "what_happens_to_you": "Hackers who breach email accounts immediately search for words like 'wallet', 'seed', 'phrase', or standard BIP-39 words. Disguising the subject line doesn't stop automated text scans.",
                "simulated_loss_percent": 100
            }
        ],
        "lesson_takeaway": "Keep your seed phrase 100% offline. No screenshots, no cloud notes, no email drafts."
    },
    {
        "id": "Q09",
        "reason_category": "malware_infostealer",
        "difficulty": "intermediate",
        "scenario_title": "The 'Web3 Job Interview' Code Test / Meeting App",
        "scenario_prompt": "A recruiter on LinkedIn/Telegram offers you a high-paying remote Web3 job and sends a ZIP file (or a custom 'Zoom/Meet audio fix' installer) to run before the interview on the same laptop where you keep your browser crypto wallet. What do you do?",
        "options": [
            {
                "id": "A",
                "text": "Run the file right away so I don't miss the interview opportunity.",
                "is_correct": False,
                "consequence_title": "Infostealer Malware Silently Empties Your Browser Wallets",
                "what_happens_to_you": "Fake Web3 job interviews are one of the most active malware campaigns in crypto. Running the script silently steals your browser wallet vault files, Chrome saved passwords, and clipboard contents, draining every hot wallet on your machine within minutes.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Refuse to run untrusted binaries or scripts on any machine with crypto wallets (use an isolated VM or decline).",
                "is_correct": True,
                "consequence_title": "Safe! You Blocked an Infostealer Attack",
                "what_happens_to_you": "Your computer and wallets stay clean. Real companies use standard web-based Google Meet/Zoom without custom downloads.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "Never run cracked software, untrusted installers, or stranger-sent scripts on a device with crypto wallets."
    },
    {
        "id": "Q10",
        "reason_category": "malicious_token_honeypot",
        "difficulty": "intermediate",
        "scenario_title": "The Meme Coin That Only Goes Straight Up (+900% in 1 Hour)",
        "scenario_prompt": "You spot a brand-new meme coin on a DEX chart with ONLY green candles, zero red candles, and a Telegram group screaming '100x SOON!'. You check the transaction feed and notice dozens of people buying, but only ONE wallet (the deployer) has ever sold. What do you do?",
        "options": [
            {
                "id": "A",
                "text": "Buy $500 immediately before it goes up another 10x!",
                "is_correct": False,
                "consequence_title": "Trapped in a Honeypot Token!",
                "what_happens_to_you": "That's why there are no red candles: the token's smart contract has a hidden blacklist/sell-block that prevents anyone except the scammer from selling. Your $500 buys tokens you can NEVER sell, while the scammer drains the liquidity pool.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Check the contract on a honeypot scanner (Honeypot.is / GoPlus / Token Sniffer) and walk away.",
                "is_correct": True,
                "consequence_title": "Safe! You Recognized a Honeypot",
                "what_happens_to_you": "An all-green chart with zero sells from regular buyers is a massive red flag. Scanning first saved your $500.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "Always check new token contracts with a honeypot detector before buying, if nobody else can sell, neither can you."
    },
    {
        "id": "Q11",
        "reason_category": "rug_pull_exit_scam",
        "difficulty": "intermediate",
        "scenario_title": "The Anonymous 15,000% APY Yield Farm",
        "scenario_prompt": "A brand-new DeFi farm launches today promising 15,000% APY if you stake your ETH/USDC. The team is anonymous, there is no audit, and the contract has an `emergencyWithdrawAll` function controlled by a single admin wallet with no timelock. What do you do?",
        "options": [
            {
                "id": "A",
                "text": "Deposit $2,000 for just 24 hours to grab the crazy yield, then pull out.",
                "is_correct": False,
                "consequence_title": "Rug Pulled in 3 Hours!",
                "what_happens_to_you": "Three hours later, the anonymous founder calls `emergencyWithdrawAll` (an admin drain), pulls every cent of ETH and USDC from the pool, deletes the Telegram/X accounts, and vanishes. Your $2,000 is gone.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Skip it, unsustainable APY + single-key admin control with no timelock is a textbook rug pull.",
                "is_correct": True,
                "consequence_title": "Safe! You Avoided an Exit Scam",
                "what_happens_to_you": "In crypto, if you don't know where the yield comes from, YOU are the yield.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "Extreme APYs + anonymous teams + unaudited single-admin contracts = high rug-pull risk."
    },
    {
        "id": "Q12",
        "reason_category": "cex_hack_custody_failure",
        "difficulty": "beginner",
        "scenario_title": "Leaving Your Entire Life Savings on One Exchange",
        "scenario_prompt": "You've accumulated $20,000 in Bitcoin and Ethereum on a centralized exchange. You don't plan to trade it for years, and the exchange is offering a small interest rate if you leave it there. What's the safest strategy?",
        "options": [
            {
                "id": "A",
                "text": "Leave all $20,000 on the exchange forever so I don't have to learn about wallets.",
                "is_correct": False,
                "consequence_title": "Exposed to Exchange Hack or Bankruptcy Freeze",
                "what_happens_to_you": "History is full of major CEX collapses and hacks (Mt. Gox, FTX, Celsius, Bybit, etc. - over $3.4B+ in CEX hacks alone in our dataset). If the platform is hacked or goes insolvent, withdrawals freeze immediately and you may lose access to your funds for years or permanently.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Move long-term holdings to a hardware wallet I control, and only keep active trading money on an exchange with app-based 2FA.",
                "is_correct": True,
                "consequence_title": "Safe! 'Not Your Keys, Not Your Coins'",
                "what_happens_to_you": "Even if an exchange goes bankrupt tomorrow, your long-term savings sit safely on the blockchain under your own private keys.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "Use exchanges to buy/trade, not as a permanent bank vault. Move long-term holdings to self-custody."
    },
    {
        "id": "Q13",
        "reason_category": "frontend_dns_hijack",
        "difficulty": "intermediate",
        "scenario_title": "Your Trusted Bookmarked DeFi Site Acts Weird",
        "scenario_prompt": "You open your real, bookmarked DeFi swap website. Suddenly a banner pops up: 'Security Upgrade: Click Approve to migrate your liquidity.' Your wallet simulation warns: 'Transferring ALL your USDC to an unknown unverified address.' What do you do?",
        "options": [
            {
                "id": "A",
                "text": "Click Confirm anyway. I used my real bookmark, so the site must be safe.",
                "is_correct": False,
                "consequence_title": "Hit by a Compromised Frontend / DNS Hijack!",
                "what_happens_to_you": "Even legitimate projects get their DNS or hosting hacked (over $7.9B in frontend & infrastructure incidents tracked in our dataset). The hackers replaced the normal UI with a drainer, and clicking Confirm sent your USDC straight to them.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Reject the transaction immediately and check the project's official X/Discord for a hack alert.",
                "is_correct": True,
                "consequence_title": "Safe! Reading Your Wallet Prompt Saved You",
                "what_happens_to_you": "Always trust what the transaction simulation says will leave your wallet, never blindly trust a website UI, even a bookmarked one.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "Even real bookmarked websites can suffer DNS/frontend hijacks. Always read your wallet's transaction preview before signing."
    },
    {
        "id": "Q14",
        "reason_category": "smart_contract_exploit",
        "difficulty": "intermediate",
        "scenario_title": "Going All-In on a Brand-New DeFi Protocol",
        "scenario_prompt": "A hyped new DeFi protocol launched 2 days ago with $50M deposited and says 'Audited!' on its homepage. You're thinking of putting 100% of your portfolio into it. What's the smarter move?",
        "options": [
            {
                "id": "A",
                "text": "Put 100% of my portfolio in, it says 'Audited!', which means it cannot be hacked.",
                "is_correct": False,
                "consequence_title": "Smart Contract Exploit Wipes Out Your Entire Portfolio",
                "what_happens_to_you": "Hundreds of 'audited' protocols have been drained due to reentrancy, access control, or logic bugs (819 smart contract exploits totaling $2.96B+ in our dataset). Because you put 100% in one brand-new contract, a single bug wipes out everything you own.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Never put all my funds in one DeFi protocol, wait for battle-testing, verify audits, and only risk a small slice.",
                "is_correct": True,
                "consequence_title": "Safe! Smart Risk Management",
                "what_happens_to_you": "Diversifying and letting new protocols prove themselves over time protects you from losing everything to a single code bug.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "'Audited' does NOT mean 'unhackable'. Never put all your crypto into a single DeFi smart contract."
    },
    {
        "id": "Q15",
        "reason_category": "bridge_cross_chain_hack",
        "difficulty": "intermediate",
        "scenario_title": "Holding Bridged Wrapped Tokens Long-Term",
        "scenario_prompt": "You bridged $5,000 of ETH through a small, obscure third-party bridge onto a new chain and received 'bETH' (bridged wrapped ETH). Should you hold 'bETH' long-term on that chain?",
        "options": [
            {
                "id": "A",
                "text": "Sure, 'bETH' is always guaranteed to be worth 1 real ETH forever.",
                "is_correct": False,
                "consequence_title": "Bridge Hack Depegs Your Wrapped Tokens!",
                "what_happens_to_you": "Cross-chain bridges are among the biggest targets in crypto history ($3.7B+ lost across 137 bridge hacks in our dataset). If hackers drain the ETH locked inside that bridge, your 'bETH' loses its backing and can crash 80-99% overnight.",
                "simulated_loss_percent": 90
            },
            {
                "id": "B",
                "text": "Prefer official canonical bridges or swap into native assets for long-term storage.",
                "is_correct": True,
                "consequence_title": "Safe! You Minimized Bridge Risk",
                "what_happens_to_you": "Holding native assets (or using battle-tested canonical bridges) prevents your savings from depending on a third-party bridge vault.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "Bridged/wrapped tokens carry the risk of the bridge being hacked. Hold native assets for long-term storage."
    },
    {
        "id": "Q16",
        "reason_category": "oracle_price_manipulation",
        "difficulty": "advanced",
        "scenario_title": "Depositing Into a Lending Pool That Accepts Tiny Meme Coins as Collateral",
        "scenario_prompt": "A small DeFi lending protocol offers 25% APY to deposit USDC because it lets borrowers use obscure, low-liquidity tokens as collateral using a single DEX spot price. What's the hidden danger?",
        "options": [
            {
                "id": "A",
                "text": "No danger, the borrower has to put up collateral, so my USDC is 100% protected.",
                "is_correct": False,
                "consequence_title": "Flash Loan Oracle Attack Drains Your USDC!",
                "what_happens_to_you": "An attacker takes a $10M flash loan, pumps the thin collateral token's spot price 10x for one block, borrows ALL the real USDC from the pool against artificially inflated collateral, and walks away. Your USDC is replaced by worthless bad debt.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Avoid lending pools that rely on thin spot prices, stick to established protocols using decentralized oracles (like Chainlink) and safe collateral.",
                "is_correct": True,
                "consequence_title": "Safe! You Spotted Oracle Manipulation Risk",
                "what_happens_to_you": "165 oracle/price manipulation attacks have drained over $900M in DeFi. Choosing protocols with robust price feeds protects your deposits.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "High lending APYs often hide bad-collateral or oracle-manipulation risk that can leave lenders with unwithdrawable bad debt."
    },
    {
        "id": "Q17",
        "reason_category": "governance_market_manipulation",
        "difficulty": "advanced",
        "scenario_title": "50x Leverage on a Low-Cap Token",
        "scenario_prompt": "You see a small altcoin trending on social media and decide to open a 50x leveraged long trade on a perpetuals exchange because 'it only needs to go up 2% to double my money!' What happens if a whale dumps for 5 seconds?",
        "options": [
            {
                "id": "A",
                "text": "It's fine, the price will probably bounce back in a minute.",
                "is_correct": False,
                "consequence_title": "Instantly Liquidated to $0!",
                "what_happens_to_you": "At 50x leverage, a tiny ~2% downward wick triggers automatic forced liquidation. Even if the coin bounces back 10 seconds later and hits an all-time high, your position is already closed permanently at a 100% loss.",
                "simulated_loss_percent": 100
            },
            {
                "id": "B",
                "text": "Avoid high leverage, especially on volatile, low-cap crypto tokens.",
                "is_correct": True,
                "consequence_title": "Safe! You Survived Volatility",
                "what_happens_to_you": "Holding spot assets without high leverage means short-term wicks and market manipulation can't forcibly liquidate you.",
                "simulated_loss_percent": 0
            }
        ],
        "lesson_takeaway": "High leverage + crypto volatility = rapid liquidation. Spot holding can't be liquidated by a 5-second wick."
    }
]

# Enrich each quiz question with live stats & real examples from our 18,773-record dataset
enriched_quiz = []
for q in QUIZ_SCENARIOS:
    cat = taxonomy.get(q["reason_category"], {})
    q_copy = dict(q)
    q_copy["reason_title"] = cat.get("title", q["reason_category"])
    q_copy["real_world_stats"] = {
        "documented_incidents_in_dataset": cat.get("incident_count", 0),
        "documented_loss_usd": cat.get("total_documented_loss_usd", 0),
        "real_examples": cat.get("notable_real_examples", [])[:3]
    }
    enriched_quiz.append(q_copy)

quiz_out = os.path.join(OUT_DIR, "quiz_bank.json")
with open(quiz_out, "w", encoding="utf-8") as f:
    json.dump(enriched_quiz, f, ensure_ascii=False, indent=2)

print(f"Created {len(enriched_quiz)} interactive quiz scenarios in {quiz_out}")
