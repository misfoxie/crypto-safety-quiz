(function () {
  const DATA = window.CRYPTO_SAFETY_DATA;
  if (!DATA) {
    console.error("CRYPTO_SAFETY_DATA not loaded.");
    return;
  }

  // Helpers
  const fmtMoney = (n) => {
    if (n === null || n === undefined) return "Undisclosed";
    if (n >= 1e9) return "$" + (n / 1e9).toFixed(2) + "B";
    if (n >= 1e6) return "$" + (n / 1e6).toFixed(2) + "M";
    if (n >= 1e3) return "$" + Math.round(n).toLocaleString();
    return "$" + Math.round(n);
  };
  const fmtExact = (n) => "$" + Math.max(0, Math.round(n)).toLocaleString();
  const esc = (s) =>
    String(s || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  // Populate Hero Stats
  document.getElementById("stat-total-incidents").textContent =
    DATA.summary.total_records.toLocaleString();
  document.getElementById("stat-total-usd").textContent = fmtMoney(
    DATA.summary.total_documented_loss_usd
  );

  const beginnerCount = DATA.quiz_bank.filter((q) => q.difficulty === "beginner").length;
  const interCount = DATA.quiz_bank.filter((q) => q.difficulty !== "beginner").length;
  document.getElementById("mode-count-all").textContent = `${DATA.quiz_bank.length} real scenarios • All levels`;
  document.getElementById("mode-count-beginner").textContent = `${beginnerCount} beginner scenarios • Core scams & wallets`;
  document.getElementById("mode-count-intermediate").textContent = `${interCount} DeFi & advanced traps`;

  // ==================== TAB NAVIGATION ====================
  const navTabs = document.querySelectorAll(".nav-tab");
  const tabPanels = document.querySelectorAll(".tab-panel");
  function switchTab(tabName) {
    navTabs.forEach((b) => {
      const active = b.dataset.tab === tabName;
      b.classList.toggle("active", active);
      b.setAttribute("aria-selected", active ? "true" : "false");
    });
    tabPanels.forEach((p) => {
      p.classList.toggle("active", p.id === "tab-" + tabName);
    });
    const fw = document.getElementById("floating-wallet");
    if (fw) {
      const arenaVisible = !document.getElementById("quiz-arena").classList.contains("hidden");
      fw.classList.toggle("hidden", !(tabName === "quiz" && arenaVisible));
    }
  }
  navTabs.forEach((btn) => btn.addEventListener("click", () => switchTab(btn.dataset.tab)));

  // ==================== QUIZ STATE ====================
  let startBalance = 10000;
  let currentGameType = "newbie"; // "newbie" or "pro"
  let selectedMode = "all";
  let newbieQuizCount = DATA.quiz_bank.length;
  let proQuizCount = Math.min(25, (DATA.pro_quiz_bank || []).length);
  let activeQuestions = [];
  let currentIdx = 0;
  let walletBalance = startBalance;
  let totalLost = 0;
  let correctCount = 0;
  let streak = 0;
  let bestStreak = 0;
  let missedQuestions = [];
  let answered = false;

  const elStart = document.getElementById("quiz-start");
  const elArena = document.getElementById("quiz-arena");
  const elResults = document.getElementById("quiz-results");
  const elHud = document.getElementById("wallet-hud");
  const elBalance = document.getElementById("wallet-balance");
  const elDelta = document.getElementById("wallet-delta");
  const elBarFill = document.getElementById("wallet-bar-fill");
  const elProgress = document.getElementById("hud-progress");
  const elTimer = document.getElementById("hud-timer");
  const elStreak = document.getElementById("hud-streak");
  const elStatus = document.getElementById("hud-status");
  const elFloatWallet = document.getElementById("floating-wallet");
  const elFwBalance = document.getElementById("fw-balance");
  const elFwDelta = document.getElementById("fw-delta");
  const elFwBarFill = document.getElementById("fw-bar-fill");
  const elFwProgress = document.getElementById("fw-progress");
  const elFwTimer = document.getElementById("fw-timer");
  const elFwStreak = document.getElementById("fw-streak");

  // Timer state
  let quizStartTime = 0;
  let elapsedSeconds = 0;
  let timerInterval = null;
  let lastResultData = null;

  function formatDuration(sec) {
    const s = Math.max(0, Math.floor(sec));
    const mins = Math.floor(s / 60);
    const rem = s % 60;
    return `${String(mins).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
  }

  function startQuizTimer() {
    clearInterval(timerInterval);
    quizStartTime = Date.now();
    elapsedSeconds = 0;
    const initial = "00:00";
    if (elTimer) elTimer.textContent = initial;
    if (elFwTimer) elFwTimer.textContent = `⏱ ${initial}`;
    timerInterval = setInterval(() => {
      elapsedSeconds = Math.floor((Date.now() - quizStartTime) / 1000);
      const txt = formatDuration(elapsedSeconds);
      if (elTimer) elTimer.textContent = txt;
      if (elFwTimer) elFwTimer.textContent = `⏱ ${txt}`;
    }, 500);
  }

  function stopQuizTimer() {
    if (timerInterval) {
      clearInterval(timerInterval);
      timerInterval = null;
      elapsedSeconds = Math.max(1, Math.floor((Date.now() - quizStartTime) / 1000));
    }
  }

  const elScenarioCard = document.getElementById("scenario-card");
  const elOutcomePanel = document.getElementById("outcome-panel");

  function getNewbiePool() {
    if (selectedMode === "beginner") {
      return DATA.quiz_bank.filter((q) => q.difficulty === "beginner");
    }
    if (selectedMode === "intermediate") {
      return DATA.quiz_bank.filter((q) => q.difficulty !== "beginner");
    }
    return [...DATA.quiz_bank];
  }

  const newbieSlider = document.getElementById("newbie-count-slider");
  const newbieDisplay = document.getElementById("newbie-count-display");
  const newbiePills = document.querySelectorAll("#newbie-count-pills .count-pill");
  const btnStartNewbie = document.getElementById("btn-start-quiz");

  function syncNewbieCountUI(val) {
    const maxLen = getNewbiePool().length;
    newbieSlider.max = maxLen;
    newbieQuizCount = Math.max(1, Math.min(val, maxLen));
    newbieSlider.value = newbieQuizCount;
    newbieDisplay.textContent = `${newbieQuizCount} ${newbieQuizCount === 1 ? "quiz" : "quizzes"}`;
    btnStartNewbie.textContent = `Start Simulation (${newbieQuizCount} Qs) with $10,000 →`;
    newbiePills.forEach((p) => {
      const isAll = p.dataset.count === "all";
      const c = isAll ? maxLen : parseInt(p.dataset.count, 10);
      if (isAll) {
        p.textContent = `All (${maxLen})`;
        p.classList.remove("hidden");
        p.disabled = false;
      } else {
        const tooBig = c >= maxLen;
        p.classList.toggle("hidden", tooBig);
        p.disabled = tooBig;
      }
      p.classList.toggle("active", c === newbieQuizCount);
    });
  }

  newbiePills.forEach((pill) => {
    pill.addEventListener("click", () => {
      const maxLen = getNewbiePool().length;
      const val = pill.dataset.count === "all" ? maxLen : parseInt(pill.dataset.count, 10);
      syncNewbieCountUI(val);
    });
  });
  newbieSlider.addEventListener("input", () => syncNewbieCountUI(parseInt(newbieSlider.value, 10)));

  // Mode selection (Newbie)
  document.querySelectorAll(".mode-card").forEach((card) => {
    card.addEventListener("click", () => {
      document.querySelectorAll(".mode-card").forEach((c) => c.classList.remove("selected"));
      card.classList.add("selected");
      selectedMode = card.dataset.mode;
      syncNewbieCountUI(getNewbiePool().length);
    });
  });
  syncNewbieCountUI(DATA.quiz_bank.length);

  // Question-count picker (Pro)
  const proMax = (DATA.pro_quiz_bank || []).length;
  const proSlider = document.getElementById("pro-count-slider");
  const proDisplay = document.getElementById("pro-count-display");
  const proPills = document.querySelectorAll("#pro-count-pills .count-pill");
  const btnStartPro = document.getElementById("btn-start-pro");

  function syncProCountUI(val) {
    proSlider.max = proMax;
    proQuizCount = Math.max(1, Math.min(val, proMax));
    proSlider.value = proQuizCount;
    proDisplay.textContent = `${proQuizCount} ${proQuizCount === 1 ? "quiz" : "quizzes"}`;
    btnStartPro.textContent = `Start Pro Gauntlet (${proQuizCount} Qs) with $50,000 →`;
    proPills.forEach((p) => {
      const c = parseInt(p.dataset.count, 10);
      p.classList.toggle("active", c === proQuizCount);
    });
  }

  proPills.forEach((pill) => {
    pill.addEventListener("click", () => syncProCountUI(parseInt(pill.dataset.count, 10)));
  });
  proSlider.addEventListener("input", () => syncProCountUI(parseInt(proSlider.value, 10)));
  syncProCountUI(proQuizCount);

  function startQuiz(customList, gameType) {
    currentGameType = gameType || "newbie";
    startBalance = currentGameType === "pro" ? 50000 : 10000;

    if (customList && customList.length) {
      activeQuestions = shuffleArray(customList);
    } else if (currentGameType === "pro") {
      const pool = shuffleArray(DATA.pro_quiz_bank || []);
      activeQuestions = pool.slice(0, proQuizCount);
    } else {
      const pool = shuffleArray(getNewbiePool());
      activeQuestions = pool.slice(0, newbieQuizCount);
    }

    currentIdx = 0;
    walletBalance = startBalance;
    totalLost = 0;
    correctCount = 0;
    streak = 0;
    bestStreak = 0;
    missedQuestions = [];

    switchTab("quiz");
    if (currentGameType === "pro") {
      navTabs.forEach((b) => {
        const isPro = b.dataset.tab === "pro";
        b.classList.toggle("active", isPro);
        b.setAttribute("aria-selected", isPro ? "true" : "false");
      });
    }
    elStart.classList.add("hidden");
    elResults.classList.add("hidden");
    elArena.classList.remove("hidden");
    if (elFloatWallet) elFloatWallet.classList.remove("hidden");
    const sharedBanner = document.getElementById("shared-result-banner");
    if (sharedBanner) sharedBanner.classList.add("hidden");

    startQuizTimer();
    updateHud(0, "neutral");
    renderQuestion();
  }

  function animateBalance(fromVal, toVal) {
    const duration = 520;
    const start = performance.now();
    function tick(now) {
      const p = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      const cur = fromVal + (toVal - fromVal) * eased;
      const formatted = fmtExact(cur);
      elBalance.textContent = formatted;
      if (elFwBalance) elFwBalance.textContent = formatted;
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  let toastTimer = null;
  function showAnswerFeedback(isCorrect, text) {
    const toast = document.getElementById("answer-toast");
    const flash = document.getElementById("screen-flash");
    if (flash) {
      flash.className = "screen-flash";
      void flash.offsetWidth;
      flash.classList.add(isCorrect ? "flash-safe" : "flash-wrong");
    }
    if (toast) {
      clearTimeout(toastTimer);
      toast.className = "answer-toast " + (isCorrect ? "toast-safe" : "toast-wrong");
      toast.textContent = text;
      void toast.offsetWidth;
      toast.classList.add("show");
      toastTimer = setTimeout(() => toast.classList.remove("show"), 2000);
    }
  }

  function spawnFloatingLoss(amount) {
    const walletLeft = document.querySelector(".wallet-left");
    if (!walletLeft) return;
    const el = document.createElement("span");
    el.className = "floating-loss";
    el.textContent = `-${fmtExact(amount)}`;
    walletLeft.appendChild(el);
    setTimeout(() => el.remove(), 1150);
  }

  function spawnConfetti(anchorEl) {
    const fx = document.getElementById("fx-layer");
    if (!fx) return;
    const rect = anchorEl ? anchorEl.getBoundingClientRect() : { left: window.innerWidth / 2, top: window.innerHeight / 3, width: 0, height: 0 };
    const cx = rect.left + rect.width / 2;
    const cy = rect.top + rect.height / 2;
    const colors = ["#5b6ee1", "#34a873", "#f0a44b", "#7dd3fc", "#a78bfa", "#f472b6"];
    for (let i = 0; i < 24; i++) {
      const dot = document.createElement("span");
      dot.className = "confetti-dot";
      const angle = (Math.PI * 2 * i) / 24 + (Math.random() - 0.5) * 0.4;
      const dist = 60 + Math.random() * 110;
      dot.style.left = cx + "px";
      dot.style.top = cy + "px";
      dot.style.background = colors[i % colors.length];
      dot.style.setProperty("--dx", `${Math.cos(angle) * dist}px`);
      dot.style.setProperty("--dy", `${Math.sin(angle) * dist - 20}px`);
      dot.style.setProperty("--rot", `${(Math.random() - 0.5) * 420}deg`);
      dot.style.setProperty("--dur", `${650 + Math.random() * 350}ms`);
      fx.appendChild(dot);
      setTimeout(() => dot.remove(), 1100);
    }
  }

  function updateHud(lossAmount, state) {
    const progText = `${Math.min(currentIdx + 1, activeQuestions.length)} / ${activeQuestions.length}`;
    elProgress.textContent = progText;
    elStreak.textContent = `${streak} 🔥`;
    const pct = Math.max(0, (walletBalance / startBalance) * 100);
    elBarFill.style.width = pct + "%";
    elBarFill.classList.toggle("low", pct <= 45);

    if (elFwProgress) elFwProgress.textContent = `${Math.min(currentIdx + 1, activeQuestions.length)}/${activeQuestions.length}`;
    if (elFwStreak) elFwStreak.textContent = `${streak}🔥`;
    if (elFwBarFill) {
      elFwBarFill.style.width = pct + "%";
      elFwBarFill.classList.toggle("low", pct <= 45);
    }

    elHud.classList.remove("hud-danger", "hud-safe", "nudge");
    void elHud.offsetWidth; // restart animation cleanly
    if (elFloatWallet) {
      elFloatWallet.classList.remove("fw-danger", "fw-safe", "nudge");
      void elFloatWallet.offsetWidth;
    }

    if (state === "danger") {
      elHud.classList.add("hud-danger", "nudge");
      elDelta.textContent = `-${fmtExact(lossAmount)}`;
      elDelta.classList.remove("hidden", "pop");
      void elDelta.offsetWidth;
      elDelta.classList.add("pop");
      elStatus.textContent = walletBalance <= 0 ? "WALLET WIPED" : "DRAINED";
      elStatus.className = "status-pill status-rekt";
      if (elFloatWallet) elFloatWallet.classList.add("fw-danger", "nudge");
      if (elFwDelta) {
        elFwDelta.textContent = `-${fmtExact(lossAmount)}`;
        elFwDelta.classList.remove("hidden");
      }
    } else if (state === "safe") {
      elHud.classList.add("hud-safe");
      elDelta.classList.add("hidden");
      elStatus.textContent = "PROTECTED";
      elStatus.className = "status-pill status-safe";
      if (elFloatWallet) elFloatWallet.classList.add("fw-safe");
      if (elFwDelta) elFwDelta.classList.add("hidden");
    } else {
      elBalance.textContent = fmtExact(walletBalance);
      if (elFwBalance) elFwBalance.textContent = fmtExact(walletBalance);
      elDelta.classList.add("hidden");
      if (elFwDelta) elFwDelta.classList.add("hidden");
      elStatus.textContent = "PROTECTED";
      elStatus.className = "status-pill status-safe";
    }
  }

  function shuffleArray(list) {
    const arr = [...list];
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
  }

  let bankruptTimer = null;

  function getStakeForQuestion() {
    // 5 full mistakes = $0 wallet wipe (forced game over)
    return Math.round(startBalance / Math.min(activeQuestions.length, 5));
  }

  function renderQuestion() {
    clearTimeout(bankruptTimer);
    answered = false;
    const q = activeQuestions[currentIdx];
    const stake = getStakeForQuestion();

    elOutcomePanel.classList.add("hidden");
    elScenarioCard.classList.remove("hidden");

    const diffEl = document.getElementById("q-difficulty");
    diffEl.textContent = q.difficulty.toUpperCase();
    diffEl.className = `badge badge-${q.difficulty}`;

    document.getElementById("q-category").textContent = q.reason_title;
    document.getElementById("q-stake").textContent = `At Risk: ${fmtExact(stake)}`;
    document.getElementById("q-title").textContent = q.scenario_title;
    document.getElementById("q-prompt").textContent = q.scenario_prompt;

    const optsEl = document.getElementById("q-options");
    optsEl.innerHTML = "";

    const letters = ["A", "B", "C", "D", "E"];
    const renderedOptions = shuffleArray(q.options);

    renderedOptions.forEach((opt, idx) => {
      const btn = document.createElement("button");
      btn.className = "option-btn";
      const displayLetter = letters[idx] || opt.id;
      btn.innerHTML = `<span class="option-letter">${esc(displayLetter)}</span><span class="option-text">${esc(opt.text)}</span>`;
      btn.addEventListener("click", () => handleAnswer(q, opt, btn, stake, renderedOptions));
      optsEl.appendChild(btn);
    });

    elProgress.textContent = `${currentIdx + 1} / ${activeQuestions.length}`;
    if (elFwProgress) elFwProgress.textContent = `${currentIdx + 1}/${activeQuestions.length}`;
  }

  function handleAnswer(q, opt, clickedBtn, stake, renderedOptions) {
    if (answered) return;
    answered = true;

    const allBtns = document.querySelectorAll("#q-options .option-btn");
    allBtns.forEach((b, idx) => {
      b.disabled = true;
      if (renderedOptions[idx].is_correct) {
        b.classList.add("opt-correct");
        const letter = b.querySelector(".option-letter");
        if (letter) letter.textContent = "✓";
        const tag = document.createElement("span");
        tag.className = "option-tag option-tag-safe";
        tag.textContent = opt.is_correct ? "✓ RIGHT CHOICE" : "✓ SAFE OPTION";
        b.appendChild(tag);
      }
    });

    const outcomePanel = elOutcomePanel;
    const txReceipt = document.getElementById("tx-receipt");
    const cSteps = document.getElementById("consequence-steps");

    if (opt.is_correct) {
      correctCount++;
      streak++;
      if (streak > bestStreak) bestStreak = streak;
      updateHud(0, "safe");
      spawnConfetti(clickedBtn);
      showAnswerFeedback(true, `✓ Safe Choice! Wallet Protected (${streak}🔥 streak)`);

      outcomePanel.className = "card outcome-panel outcome-safe";
      document.getElementById("outcome-icon").textContent = "🛡️";
      document.getElementById("outcome-kicker").textContent = "SMART MOVE: WALLET PROTECTED";
      txReceipt.classList.add("hidden");
      cSteps.classList.add("hidden");
    } else {
      clickedBtn.classList.add("opt-wrong");
      const wrongLetter = clickedBtn.querySelector(".option-letter");
      if (wrongLetter) wrongLetter.textContent = "✕";
      streak = 0;
      missedQuestions.push(q);

      const lossPct = (opt.simulated_loss_percent || 100) / 100;
      const lossAmt = Math.min(walletBalance, Math.round(stake * lossPct));
      const prevBal = walletBalance;
      walletBalance = Math.max(0, walletBalance - lossAmt);
      totalLost += lossAmt;

      const wrongTag = document.createElement("span");
      wrongTag.className = "option-tag option-tag-wrong";
      wrongTag.textContent = `✕ WRONG • -${fmtExact(lossAmt)}`;
      clickedBtn.appendChild(wrongTag);

      animateBalance(prevBal, walletBalance);
      spawnFloatingLoss(lossAmt);
      updateHud(lossAmt, "danger");
      showAnswerFeedback(false, `✕ Wrong Choice - You Lost ${fmtExact(lossAmt)}!`);

      outcomePanel.className = "card outcome-panel outcome-danger";
      document.getElementById("outcome-icon").textContent = "⚠️";
      document.getElementById("outcome-kicker").textContent = "OH NO: HERE IS WHAT HAPPENS NEXT";
      txReceipt.classList.remove("hidden");
      cSteps.classList.remove("hidden");
      document.getElementById("c-step-1").textContent = "You took the risky action (" + q.reason_title + ")";
      document.getElementById("c-step-2").textContent = "Automated attacker / trap triggers immediately";
      document.getElementById("c-step-3").textContent = `-${fmtExact(lossAmt)} lost permanently on-chain`;
      document.getElementById("tx-lost-amount").textContent = `-${fmtExact(lossAmt)} (${opt.simulated_loss_percent || 100}% of stake)`;
    }

    document.getElementById("outcome-title").textContent = opt.consequence_title;
    document.getElementById("outcome-explanation").textContent = opt.what_happens_to_you;
    document.getElementById("outcome-lesson").textContent = q.lesson_takeaway;

    // Real-world proof
    const stats = q.real_world_stats || {};
    const incCount = stats.documented_incidents_in_dataset || 0;
    const usdLoss = stats.documented_loss_usd || 0;
    document.getElementById("proof-stats").textContent =
      incCount > 0
        ? `${incCount.toLocaleString()} incidents${usdLoss > 0 ? " • " + fmtMoney(usdLoss) + " lost" : ""}`
        : "Common individual user mistake";

    const exEl = document.getElementById("proof-examples");
    exEl.innerHTML = "";
    const examples = stats.real_examples || [];
    if (examples.length === 0) {
      exEl.innerHTML = `<div class="proof-item"><div class="proof-desc">Individual wallet/transfer mistakes happen daily across exchanges and self-custody wallets and are rarely reported in public protocol hack trackers, making prevention essential.</div></div>`;
    } else {
      examples.forEach((ex) => {
        const div = document.createElement("div");
        div.className = "proof-item";
        div.innerHTML = `
          <div class="proof-item-top">
            <span>${esc(ex.incident_name)} ${ex.date ? "(" + esc(ex.date) + ")" : ""}</span>
            ${ex.amount_lost_usd ? `<span class="proof-loss">-${fmtMoney(ex.amount_lost_usd)}</span>` : ""}
          </div>
          <div class="proof-desc">${esc(ex.why_money_was_lost || ex.description)}</div>
        `;
        exEl.appendChild(div);
      });
    }

    const nextBtn = document.getElementById("btn-next-question");
    if (walletBalance <= 0) {
      nextBtn.className = "btn btn-danger btn-lg";
      nextBtn.textContent = "💀 Wallet Wiped ($0): Viewing Results...";
      showAnswerFeedback(false, "💀 Wallet Hit $0! Game Over - Showing Final Results...");
      clearTimeout(bankruptTimer);
      bankruptTimer = setTimeout(() => {
        showResults();
        window.scrollTo({ top: 0, behavior: "smooth" });
      }, 2400);
    } else {
      nextBtn.className = "btn btn-primary btn-lg";
      nextBtn.textContent =
        currentIdx + 1 < activeQuestions.length ? "Next Scenario →" : "See Final Survival Report →";
    }

    outcomePanel.classList.remove("hidden");
    outcomePanel.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function showResults() {
    clearTimeout(bankruptTimer);
    stopQuizTimer();
    elArena.classList.add("hidden");
    if (elFloatWallet) elFloatWallet.classList.add("hidden");
    elResults.classList.remove("hidden");

    const wipedOut = walletBalance <= 0;
    const pct = Math.round((correctCount / activeQuestions.length) * 100);
    const timeStr = formatDuration(elapsedSeconds);
    const kickerEl = document.querySelector(".result-kicker");
    let rank = "Totally Rekt";
    let emoji = "💀";
    let summary = "Scammers drained your simulated wallet, thankfully this was practice! Review the traps below and retry until you hit 100%.";

    if (wipedOut) {
      if (kickerEl) kickerEl.textContent = "GAME OVER: WALLET WIPED TO $0";
      rank = "Bankrupt - Wiped to $0";
      emoji = "💀";
      summary = `Your entire simulated ${fmtExact(startBalance)} wallet hit $0 after ${missedQuestions.length} costly mistakes in ${timeStr}, forcing an immediate Game Over, just like real crypto when your balance is drained. Review the traps that caught you and try again!`;
    } else {
      if (kickerEl) kickerEl.textContent = "SIMULATION COMPLETE";
      if (pct === 100) {
        rank = "Hardware Wallet Legend";
        emoji = "🏆";
        summary = `Flawless survival in ${timeStr}! You spotted every single trap without losing a cent.`;
      } else if (pct >= 80) {
        rank = "Crypto Security Pro";
        emoji = "🛡️";
        summary = `Strong instincts (${timeStr})! You dodged almost every trap. Patch the few blind spots below and you'll be rock solid.`;
      } else if (pct >= 55) {
        rank = "Cautious Newbie";
        emoji = "⚠️";
        summary = `You survived some traps in ${timeStr}, but a few realistic scams still cost you money. Review what caught you before using real funds.`;
      }
    }

    document.getElementById("result-badge-icon").textContent = emoji;
    document.getElementById("result-rank").textContent = rank;
    document.getElementById("result-summary").textContent = summary;
    document.getElementById("res-wallet").textContent = fmtExact(walletBalance);
    document.getElementById("res-score").textContent = `${correctCount} / ${activeQuestions.length} (${pct}%)`;
    document.getElementById("res-lost").textContent = `-${fmtExact(totalLost)}`;
    const resTimeEl = document.getElementById("res-time");
    if (resTimeEl) resTimeEl.textContent = timeStr;
    document.getElementById("res-streak").textContent = `${bestStreak} 🔥`;

    lastResultData = {
      mode: currentGameType === "pro" ? "Pro Gauntlet" : "Newbie Mode",
      gameType: currentGameType,
      rank,
      emoji,
      correct: correctCount,
      total: activeQuestions.length,
      pct,
      wallet: walletBalance,
      start: startBalance,
      lost: totalLost,
      time: elapsedSeconds,
      timeStr,
      streak: bestStreak
    };
    const shareStatusEl = document.getElementById("share-status");
    if (shareStatusEl) shareStatusEl.classList.add("hidden");

    const missedSec = document.getElementById("missed-section");
    const missedList = document.getElementById("missed-list");
    const retryMissedBtn = document.getElementById("btn-retry-missed");

    if (missedQuestions.length > 0) {
      missedSec.classList.remove("hidden");
      retryMissedBtn.classList.remove("hidden");
      missedList.innerHTML = missedQuestions
        .map(
          (m) => `
          <div class="missed-item">
            <div class="missed-item-title">❌ ${esc(m.scenario_title)} (${esc(m.reason_title)})</div>
            <div class="missed-item-rule">✅ ${esc(m.lesson_takeaway)}</div>
          </div>`
        )
        .join("");
    } else {
      missedSec.classList.add("hidden");
      retryMissedBtn.classList.add("hidden");
    }
  }

  document.getElementById("btn-start-quiz").addEventListener("click", () => startQuiz(null, "newbie"));
  document.getElementById("btn-start-pro").addEventListener("click", () => startQuiz(null, "pro"));
  document.getElementById("btn-next-question").addEventListener("click", () => {
    clearTimeout(bankruptTimer);
    if (walletBalance <= 0) {
      showResults();
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    currentIdx++;
    if (currentIdx < activeQuestions.length) {
      renderQuestion();
      window.scrollTo({ top: 0, behavior: "smooth" });
    } else {
      showResults();
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  });
  document.getElementById("btn-retry-missed").addEventListener("click", () => startQuiz(missedQuestions, currentGameType));
  document.getElementById("btn-restart-all").addEventListener("click", () => {
    elResults.classList.add("hidden");
    elStart.classList.remove("hidden");
    if (currentGameType === "pro") switchTab("pro");
  });
  document.getElementById("btn-go-reasons").addEventListener("click", () => switchTab("reasons"));

  // ==================== TAB 2: 16 LOSS REASONS ====================
  function renderReasons() {
    const grid = document.getElementById("reasons-grid");
    grid.innerHTML = DATA.taxonomy
      .map((t) => {
        const donts = (t.what_not_to_do || []).map((x) => `<li>${esc(x)}</li>`).join("");
        const dos = (t.what_to_do_instead || []).map((x) => `<li>${esc(x)}</li>`).join("");
        return `
          <article class="reason-card">
            <div class="reason-top">
              <div class="reason-title">${esc(t.title)}</div>
              <span class="badge badge-${t.severity === "Critical" ? "advanced" : t.severity === "High" ? "intermediate" : "beginner"}">${esc(t.severity)}</span>
            </div>
            <div class="reason-stats">
              <span class="stat-chip">${t.incident_count.toLocaleString()} incidents</span>
              ${t.total_documented_loss_usd > 0 ? `<span class="stat-chip-usd">${fmtMoney(t.total_documented_loss_usd)} lost</span>` : ""}
            </div>
            <p class="reason-summary">${esc(t.short_summary)}</p>
            <div class="reason-block reason-dont">
              <strong>❌ WHAT NOT TO DO</strong>
              <ul>${donts}</ul>
            </div>
            <div class="reason-block reason-do">
              <strong>✅ WHAT TO DO INSTEAD</strong>
              <ul>${dos}</ul>
            </div>
            <div class="reason-block reason-conseq">
              <strong>💀 WHAT HAPPENS IF YOU DO IT</strong>
              <div>${esc(t.what_happens_if_wrong)}</div>
            </div>
          </article>
        `;
      })
      .join("");
  }

  // ==================== TAB 3: REAL HACKS EXPLORER ====================
  const reasonSelect = document.getElementById("explorer-reason-filter");
  const sourceSelect = document.getElementById("explorer-source-filter");
  const searchInput = document.getElementById("explorer-search");

  DATA.taxonomy.forEach((t) => {
    const opt = document.createElement("option");
    opt.value = t.id;
    opt.textContent = `${t.title} (${t.incident_count.toLocaleString()})`;
    reasonSelect.appendChild(opt);
  });

  function renderExplorer() {
    const q = searchInput.value.trim().toLowerCase();
    const rFilter = reasonSelect.value;
    const sFilter = sourceSelect.value;

    const filtered = DATA.explorer.filter((item) => {
      if (rFilter !== "all" && item.reason_category !== rFilter) return false;
      if (sFilter !== "all" && item.source !== sFilter) return false;
      if (q) {
        const hay = `${item.name} ${item.chain} ${item.reason_title} ${item.why} ${item.description}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    document.getElementById("explorer-count").textContent =
      `Showing ${Math.min(filtered.length, 60)} of ${filtered.length} matching records (from 280 highlighted / 18,773 total collected)`;

    const listEl = document.getElementById("explorer-list");
    listEl.innerHTML = filtered
      .slice(0, 60)
      .map(
        (item) => `
        <div class="incident-row">
          <div class="incident-top">
            <span class="incident-name">${esc(item.name)} ${item.date ? `<span style="color:var(--text-muted);font-weight:500;font-size:0.84rem">• ${esc(item.date)}</span>` : ""}</span>
            <span class="incident-amount">${item.amount_usd ? "-" + fmtMoney(item.amount_usd) : "Individual Scam"}</span>
          </div>
          <div class="incident-tags">
            <span class="badge badge-cat">${esc(item.reason_title)}</span>
            <span class="badge badge-beginner">${esc(item.chain || "Multi-chain")}</span>
            <span class="badge badge-intermediate">${esc(item.target_type)}</span>
          </div>
          <div class="incident-why"><strong>Why money was lost:</strong> ${esc(item.why)}</div>
          ${item.description ? `<div class="incident-desc">${esc(item.description)}</div>` : ""}
        </div>`
      )
      .join("");
  }

  searchInput.addEventListener("input", renderExplorer);
  reasonSelect.addEventListener("change", renderExplorer);
  sourceSelect.addEventListener("change", renderExplorer);

  // ==================== ANTI-COPY PROTECTION DURING QUIZ ====================
  function blockQuizCopy(e) {
    if (!elArena.classList.contains("hidden")) {
      e.preventDefault();
      showAnswerFeedback(false, "🔒 Copying quiz questions is disabled!");
    }
  }
  ["copy", "cut", "contextmenu", "dragstart"].forEach((evt) => {
    elScenarioCard.addEventListener(evt, blockQuizCopy);
  });
  document.addEventListener("keydown", (e) => {
    if (elArena.classList.contains("hidden")) return;
    if ((e.ctrlKey || e.metaKey) && ["c", "x", "a"].includes(e.key.toLowerCase())) {
      const tag = (document.activeElement && document.activeElement.tagName) || "";
      if (tag !== "INPUT" && tag !== "TEXTAREA") {
        e.preventDefault();
        showAnswerFeedback(false, "🔒 Copying quiz questions is disabled!");
      }
    }
  });

  // ==================== PUBLISH & SHARE RESULTS ====================
  function getSharePlayerName() {
    const inp = document.getElementById("share-name");
    return (inp ? inp.value.trim() : "") || "Anonymous";
  }

  function encodeResultPayload(data) {
    const compact = {
      n: getSharePlayerName().slice(0, 28),
      m: data.mode,
      g: data.gameType,
      r: data.rank,
      e: data.emoji,
      c: data.correct,
      t: data.total,
      w: data.wallet,
      s: data.start,
      d: data.time,
      k: data.streak
    };
    const jsonStr = JSON.stringify(compact);
    const bytes = new TextEncoder().encode(jsonStr);
    let bin = "";
    bytes.forEach((b) => (bin += String.fromCharCode(b)));
    return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }

  function decodeResultPayload(code) {
    try {
      const b64 = code.replace(/-/g, "+").replace(/_/g, "/");
      const bin = atob(b64);
      const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
      const jsonStr = new TextDecoder().decode(bytes);
      return JSON.parse(jsonStr);
    } catch (e) {
      return null;
    }
  }

  function buildShareUrl(data) {
    const base = window.location.origin + window.location.pathname;
    return `${base}?r=${encodeResultPayload(data)}`;
  }

  function setShareStatus(msg) {
    const el = document.getElementById("share-status");
    if (!el) return;
    el.textContent = msg;
    el.classList.remove("hidden");
  }

  async function copyToClipboard(text, okMsg) {
    try {
      await navigator.clipboard.writeText(text);
      setShareStatus(okMsg);
      showAnswerFeedback(true, okMsg);
    } catch (e) {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      setShareStatus(okMsg);
      showAnswerFeedback(true, okMsg);
    }
  }

  function downloadResultPng(data) {
    const player = getSharePlayerName();
    const canvas = document.createElement("canvas");
    canvas.width = 1200;
    canvas.height = 630;
    const ctx = canvas.getContext("2d");

    const grad = ctx.createLinearGradient(0, 0, 1200, 630);
    grad.addColorStop(0, "#f8f7f4");
    grad.addColorStop(1, "#eef1fd");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 1200, 630);

    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = "#e2e5f0";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.roundRect(50, 45, 1100, 540, 28);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "#eef0fd";
    ctx.beginPath();
    ctx.roundRect(90, 82, 360, 42, 21);
    ctx.fill();
    ctx.fillStyle = "#5b6ee1";
    ctx.font = "700 18px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText(`DON'T GET REKT  •  ${data.mode.toUpperCase()}`, 112, 109);

    ctx.fillStyle = "#1f2430";
    ctx.font = "800 44px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText(`${data.emoji}  ${data.rank}`, 90, 190);

    ctx.fillStyle = "#525b6e";
    ctx.font = "600 24px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText(`Player: ${player}  •  Completed in ${data.timeStr}`, 90, 236);

    const stats = [
      { label: "FINAL WALLET", val: fmtExact(data.wallet), color: data.wallet > 0 ? "#25855a" : "#d9534f" },
      { label: "SURVIVAL SCORE", val: `${data.correct}/${data.total} (${data.pct}%)`, color: "#1f2430" },
      { label: "TIME TAKEN", val: data.timeStr, color: "#5b6ee1" },
      { label: "BEST STREAK", val: `${data.streak} 🔥`, color: "#c97a16" }
    ];
    stats.forEach((st, i) => {
      const x = 90 + i * 260;
      const y = 285;
      ctx.fillStyle = "#f8f7f4";
      ctx.strokeStyle = "#e6e3da";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(x, y, 240, 145, 18);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#7c8598";
      ctx.font = "700 16px 'Plus Jakarta Sans', sans-serif";
      ctx.fillText(st.label, x + 20, y + 42);

      ctx.fillStyle = st.color;
      ctx.font = "800 30px 'JetBrains Mono', monospace";
      ctx.fillText(st.val, x + 20, y + 98);
    });

    ctx.fillStyle = "#7c8598";
    ctx.font = "600 20px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText("Can you beat this score? Try it free at misfoxie.github.io/crypto-safety-quiz", 90, 520);

    const link = document.createElement("a");
    link.download = `dont-get-rekt-${data.correct}of${data.total}.png`;
    link.href = canvas.toDataURL("image/png");
    link.click();
    setShareStatus("✅ Scorecard PNG downloaded! Share it anywhere.");
    showAnswerFeedback(true, "📸 Scorecard PNG Downloaded!");
  }

  document.getElementById("btn-share-link").addEventListener("click", () => {
    if (!lastResultData) return;
    const url = buildShareUrl(lastResultData);
    copyToClipboard(url, "✅ Shareable result link copied! Anyone who opens it sees your score.");
  });

  document.getElementById("btn-download-card").addEventListener("click", () => {
    if (!lastResultData) return;
    downloadResultPng(lastResultData);
  });

  document.getElementById("btn-copy-text").addEventListener("click", () => {
    if (!lastResultData) return;
    const p = getSharePlayerName();
    const url = buildShareUrl(lastResultData);
    const txt = `${lastResultData.emoji} I played Don't Get Rekt (${lastResultData.mode}) as ${p}!\nRank: ${lastResultData.rank}\nScore: ${lastResultData.correct}/${lastResultData.total} (${lastResultData.pct}%)\nFinal Wallet: ${fmtExact(lastResultData.wallet)} / ${fmtExact(lastResultData.start)}\nTime: ${lastResultData.timeStr} | Streak: ${lastResultData.streak}🔥\nCan you beat my score? ${url}`;
    copyToClipboard(txt, "✅ Share text copied for X / Telegram / Discord!");
  });

  document.getElementById("btn-copy-bbcode").addEventListener("click", () => {
    if (!lastResultData) return;
    const p = getSharePlayerName();
    const url = buildShareUrl(lastResultData);
    const bb = `[b]Don't Get Rekt Result (${lastResultData.mode})[/b]\nPlayer: [b]${p}[/b] | Rank: [b]${lastResultData.rank}[/b]\nScore: [b]${lastResultData.correct}/${lastResultData.total} (${lastResultData.pct}%)[/b] | Final Wallet: [b]${fmtExact(lastResultData.wallet)}[/b] | Time: [b]${lastResultData.timeStr}[/b] | Best Streak: [b]${lastResultData.streak}[/b]\n[url=${url}]View my published result & try to beat it[/url]`;
    copyToClipboard(bb, "✅ Bitcointalk BBCode copied! Paste it straight into the forum.");
  });

  function checkSharedResultInUrl() {
    const params = new URLSearchParams(window.location.search);
    const code = params.get("r");
    if (!code) return;
    const d = decodeResultPayload(code);
    if (!d || typeof d.c !== "number" || typeof d.t !== "number") return;
    const pct = d.t > 0 ? Math.round((d.c / d.t) * 100) : 0;
    document.getElementById("shared-emoji").textContent = d.e || "🏆";
    document.getElementById("shared-headline").textContent = `${d.n || "Player"} scored ${d.c}/${d.t} (${pct}%)`;
    document.getElementById("shared-sub").textContent = `${d.r || "Completed"} • ${d.m || "Survival Quiz"}`;
    document.getElementById("shared-wallet").textContent = fmtExact(d.w || 0);
    document.getElementById("shared-score").textContent = `${d.c} / ${d.t}`;
    document.getElementById("shared-time").textContent = formatDuration(d.d || 0);
    document.getElementById("shared-streak").textContent = `${d.k || 0} 🔥`;

    const banner = document.getElementById("shared-result-banner");
    banner.classList.remove("hidden");

    document.getElementById("btn-close-shared").addEventListener("click", () => {
      banner.classList.add("hidden");
    });
    document.getElementById("btn-beat-score").addEventListener("click", () => {
      banner.classList.add("hidden");
      if (d.g === "pro") switchTab("pro");
      else switchTab("quiz");
    });
  }

  // Initial render
  renderReasons();
  renderExplorer();
  checkSharedResultInUrl();
})();
