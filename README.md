# Don't Get Rekt - Interactive Crypto Safety Quiz

An interactive crypto safety simulator designed to teach beginners and experienced Web3 users what to do (and what **never** to do) in crypto. Pick the wrong answer and see exactly what happens to your simulated wallet, backed by **18,773 real-world crypto hacks, scams, and phishing incidents** (\$27.7B+ documented losses).

## Features

- **Newbie Survival Quiz (17 Scenarios)**: Start with a simulated `$10,000` wallet. Choose how many quizzes to try (`1` to `17`). Every mistake costs `$2,000` and triggers a step-by-step consequence breakdown and simulated irreversible on-chain receipt. Hit `$0` and it's forced Game Over.
- **Pro Security Gauntlet (75 Scenarios)**: Built for experienced DeFi users, traders, and developers with a `$50,000` simulated portfolio (`$10,000` per mistake). Covers Permit2 drainers, Safe blind-signing, ERC-4626 inflation, LRT looping, MEV sandwiches, Lazarus `npm` repos, Solana `SetAuthority`, Telegram sniper bots, Flashbots rescues, and more.
- **16 Core Loss Reasons Encyclopedia**: Plain-English breakdown of what NOT to do, what to do instead, and what happens if you slip up.
- **Real Hacks Explorer**: Searchable database of highlighted real hacks and scams from DeFiLlama Hacks API, CryptoScamDB, and Forta Network.

## Run Locally

```bash
python -m http.server 8765 --directory web
```

Then open `http://localhost:8765/`.

## Rebuild Datasets (Optional)

```bash
python fetch_datasets.py
python build_dataset.py
python build_quiz_bank.py
python build_pro_quiz_bank.py
python build_web_data.py
```

## Deploy on GitHub Pages

This repository includes `.github/workflows/deploy-pages.yml`. Once pushed to GitHub:

1. Go to your repository **Settings -> Pages**.
2. Under **Build and deployment -> Source**, select **GitHub Actions**.
3. Push to `main` (or trigger the workflow manually) and your live site will be published at `https://<your-username>.github.io/<repo-name>/`.
