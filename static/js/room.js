(function(){
  const code = window.APP?.code;
  const pid = window.APP?.pid;
  const playersEl = document.getElementById('players');
  const roundInfo = document.getElementById('round-info');
  const choices = document.getElementById('choices');
  const historyEl = document.getElementById('history');
  const histAName = document.getElementById('history-a-name');
  const histBName = document.getElementById('history-b-name');
  const histAList = document.getElementById('history-a-list');
  const histBList = document.getElementById('history-b-list');
  const winnerOverlay = document.getElementById('winner-overlay');
  const winnerList = document.getElementById('winner-list');
  const scenarioEl = document.getElementById('scenario');
  const scenarioText = document.getElementById('scenario-text');
  let confettiIntervalId = null;

  function launchConfettiBurst(){
    if (typeof window.confetti !== 'function') return;
    const defaults = { startVelocity: 40, spread: 360, ticks: 60, zIndex: 9999 };
    window.confetti({ particleCount: 80, angle: 60, origin: { x: 0, y: 0.7 }, ...defaults });
    window.confetti({ particleCount: 80, angle: 120, origin: { x: 1, y: 0.7 }, ...defaults });
  }

  function startConfettiLoop(){
    if (confettiIntervalId || typeof window.confetti !== 'function') return;
    launchConfettiBurst();
    confettiIntervalId = setInterval(launchConfettiBurst, 2000);
  }

  function stopConfettiLoop(){
    if (confettiIntervalId){
      clearInterval(confettiIntervalId);
      confettiIntervalId = null;
    }
  }

  if (winnerOverlay){
    const obs = new MutationObserver(() => {
      const hidden = winnerOverlay.classList.contains('hidden');
      if (!hidden) startConfettiLoop(); else stopConfettiLoop();
    });
    obs.observe(winnerOverlay, { attributes: true, attributeFilter: ['class'] });
  }
  let confettiShown = false;

  function launchConfetti(){
    if (typeof window.confetti !== 'function') return;
    const duration = 3000;
    const end = Date.now() + duration;
    const defaults = { startVelocity: 40, spread: 360, ticks: 60, zIndex: 9999 };
    const interval = setInterval(() => {
      window.confetti({ particleCount: 80, angle: 60, origin: { x: 0, y: 0.7 }, ...defaults });
      window.confetti({ particleCount: 80, angle: 120, origin: { x: 1, y: 0.7 }, ...defaults });
      if (Date.now() > end) clearInterval(interval);
    }, 250);
  }
  let playersById = {};

  const nameFor = (id) => (playersById[id]?.name) || id;

  function updateScores(players){
    Object.entries(players).forEach(([id, info]) => {
      const el = document.querySelector(`[data-score="${id}"]`);
      if (el) el.textContent = info.score;
    });
    playersById = players;
  }

  function updateRoundsPlayed(roundsPlayed){
    Object.entries(roundsPlayed || {}).forEach(([id, count]) => {
      const el = document.querySelector(`[data-rounds="${id}"]`);
      if (el) el.textContent = count;
    });
  }

  function updateRound(room){
    if (!room || !room.current_round){
      roundInfo.textContent = 'Waiting for host to start a round.';
      choices.classList.add('hidden');
      if (historyEl) historyEl.classList.add('hidden');
      if (winnerOverlay) winnerOverlay.classList.add('hidden');
      if (scenarioEl) scenarioEl.classList.add('hidden');
      return;
    }
    const a = room.current_round.a;
    const b = room.current_round.b;
    const mePlaying = (pid === a || pid === b);
    roundInfo.textContent = `Playing: ${nameFor(a)} vs ${nameFor(b)}`;
    // Display scenario if available
    if (scenarioEl && scenarioText && room.current_round.scenario){
      scenarioText.textContent = room.current_round.scenario;
      scenarioEl.classList.remove('hidden');
    } else if (scenarioEl){
      scenarioEl.classList.add('hidden');
    }
    if (mePlaying && !room.current_round.resolved){
      choices.classList.remove('hidden');
    } else {
      choices.classList.add('hidden');
    }
    // Render history if present
    const hist = room.history;
    if (hist && historyEl){
      historyEl.classList.remove('hidden');
      if (histAName) histAName.textContent = `${nameFor(a)} recent choices`;
      if (histBName) histBName.textContent = `${nameFor(b)} recent choices`;
      const renderChips = (el, choicesArr) => {
        if (!el) return;
        el.innerHTML = '';
        (choicesArr || []).slice().forEach((c) => {
          const span = document.createElement('span');
          const isC = c === 'C';
          span.className = `inline-flex items-center px-2 py-1 rounded-lg text-sm font-semibold ${isC ? 'bg-emerald-100 text-emerald-700' : 'bg-rose-100 text-rose-700'}`;
          span.textContent = isC ? '🤝 C' : '🗡️ D';
          el.appendChild(span);
        });
      };
      renderChips(histAList, hist.a || []);
      renderChips(histBList, hist.b || []);
    } else if (historyEl){
      historyEl.classList.add('hidden');
    }
  }

  const ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ws/${code}`);
  ws.onmessage = (ev) => {
    try {
      const msg = JSON.parse(ev.data);
      if (msg.type === 'round_start'){
        const a = msg.players?.[0];
        const b = msg.players?.[1];
        roundInfo.textContent = `Round started: ${nameFor(a)} vs ${nameFor(b)}`;
        // Display scenario if available
        if (scenarioEl && scenarioText && msg.scenario){
          scenarioText.textContent = msg.scenario;
          scenarioEl.classList.remove('hidden');
        }
        if (msg.players.includes(pid)){
          choices.classList.remove('hidden');
        } else {
          choices.classList.add('hidden');
        }
      }
      if (msg.type === 'state'){
        const room = msg.room;
        updateScores(room?.players || {});
        updateRoundsPlayed(room?.rounds?.played);
        updateRound(room);
        // Winner overlay
        if (room?.finished && winnerOverlay){
          winnerOverlay.classList.remove('hidden');
          choices.classList.add('hidden');
          // Render winners
          if (winnerList){
            winnerList.innerHTML = '';
            (room.winners || []).forEach(w => {
              const li = document.createElement('li');
              li.className = 'flex items-center justify-between bg-slate-100 rounded-2xl px-5 py-4';
              li.innerHTML = `<span class="font-bold text-2xl">${w.name}</span><span class="text-slate-500 text-xl">Score: <span class="font-extrabold">${w.score}</span></span>`;
              winnerList.appendChild(li);
            });
          }
          if (!confettiShown){
            confettiShown = true;
            launchConfetti();
          }
        } else if (winnerOverlay){
          winnerOverlay.classList.add('hidden');
          confettiShown = false;
        }
        const cr = msg.room?.current_round;
        // In case of re-render, ensure history updates on state messages
        if (room?.history && cr){
          const a = cr.a; const b = cr.b;
          if (historyEl){
            historyEl.classList.remove('hidden');
            if (histAName) histAName.textContent = `${nameFor(a)} recent choices`;
            if (histBName) histBName.textContent = `${nameFor(b)} recent choices`;
            const renderChips = (el, choicesArr) => {
              if (!el) return;
              el.innerHTML = '';
              (choicesArr || []).slice().forEach((c) => {
                const span = document.createElement('span');
                const isC = c === 'C';
                span.className = `inline-flex items-center px-2 py-1 rounded-lg text-sm font-semibold ${isC ? 'bg-emerald-100 text-emerald-700' : 'bg-rose-100 text-rose-700'}`;
                span.textContent = isC ? '🤝 C' : '🗡️ D';
                el.appendChild(span);
              });
            };
            renderChips(histAList, room.history.a || []);
            renderChips(histBList, room.history.b || []);
          }
        }
        if (cr?.resolved){
          const a = cr.a; const b = cr.b;
          const ca = cr.choice_a; const cb = cr.choice_b;
          let text = '';
          if (ca === 'C' && cb === 'C') {
            text = `${nameFor(a)} and ${nameFor(b)} are besties 🤝`;
          } else if (ca === 'D' && cb === 'D') {
            text = `Looks like ${nameFor(a)} and ${nameFor(b)} are sworn enemies ⚔️`;
          } else if (ca === 'C' && cb === 'D') {
            text = `${nameFor(b)} backstabbed ${nameFor(a)} 🗡️`;
          } else if (ca === 'D' && cb === 'C') {
            text = `${nameFor(a)} backstabbed ${nameFor(b)} 🗡️`;
          }
          if (text) roundInfo.textContent = text;
        }
      }
    } catch(e){ console.error(e); }
  };
  window.addEventListener('pagehide', stopConfettiLoop);
  window.addEventListener('beforeunload', stopConfettiLoop);
})();
