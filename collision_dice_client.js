/* ───────────────────────────────────────────────────────────────────────────────────────────────
   Collision dice for the game page (client_screen.html / dice.html).

   1. REPLACE your rollDice(targetValues) with the version below. It is called the same way, plus an optional caption:
        rollDice([3, 5, 1], 'Head-on at 200 mph: 35d = 124 damage to each car')
      Up to 6 dice are shown at full size; more are shrunk so they all fit in the window (35 dice come out at about 0.4 size).
      It needs the two globals your page already has: diceDismissalTimer and targetRotations.

   2. ADD the rest of this file (showCollisionRolls and friends), and in startPolling, next to the other calls that use the
      game state payload (applyMovementBudgetRules(gameStatePayload) and so on), add:
        showCollisionRolls(gameStatePayload.collision_rolls);

   The server decides every die (so both players see the same numbers and nobody can change them); this page only shows them.
   ─────────────────────────────────────────────────────────────────────────────────────────────── */

function rollDice(targetValues, caption) {
    const modal = document.getElementById('diceRollModal');
    const container = document.getElementById('dice-container');
    if (!modal || !container) return;

    // If an automatic dismissal timer is still counting down from a previous roll, stop it so it cannot close this one.
    if (diceDismissalTimer) {
        clearTimeout(diceDismissalTimer);
        diceDismissalTimer = null;
    }

    const dice = targetValues.filter((v) => v >= 1 && v <= 6);
    const k = dice.length <= 6 ? 1 : Math.max(0.25, Math.min(1, Math.sqrt(6 / dice.length)));   // size of each die, 1 = full size

    container.innerHTML = '';                                   // wipe the previous dice
    container.style.gap = k < 1 ? (40 * k) + 'px' : '';
    container.style.width = k < 1 ? '95%' : '';
    container.style.padding = k < 1 ? '8px' : '';
    container.style.minHeight = k < 1 ? '0' : '';

    let cap = document.getElementById('dice-caption');           // a line of text under the dice
    if (!cap) {
        cap = document.createElement('div');
        cap.id = 'dice-caption';
        cap.style.cssText = 'color:#ffffff; font-family:monospace; font-size:16px; margin-top:8px;';
        if (container.parentNode) container.parentNode.appendChild(cap);
    }
    cap.textContent = caption || '';

    modal.style.display = 'flex';                               // open the floating window

    dice.forEach((value) => {
        const scene = document.createElement('div');
        scene.className = 'dice-scene';
        if (k < 1) scene.style.margin = (-50 * (1 - k)) + 'px';   // a smaller die takes up less room, not just looks smaller

        const cube = document.createElement('div');
        cube.className = 'cube';
        cube.innerHTML = `
            <div class="cube__face cube__face--1"><span class="pip"></span></div>
            <div class="cube__face cube__face--6"><span class="pip"></span><span class="pip"></span><span class="pip"></span><span class="pip"></span><span class="pip"></span><span class="pip"></span></div>
            <div class="cube__face cube__face--3"><span class="pip"></span><span class="pip"></span><span class="pip"></span></div>
            <div class="cube__face cube__face--4"><span class="pip"></span><span class="pip"></span><span class="pip"></span><span class="pip"></span></div>
            <div class="cube__face cube__face--2"><span class="pip"></span><span class="pip"></span></div>
            <div class="cube__face cube__face--5"><span class="pip"></span><span class="pip"></span><span class="pip"></span><span class="pip"></span><span class="pip"></span></div>
        `;
        scene.appendChild(cube);
        container.appendChild(scene);

        const extraSpinsX = (Math.floor(Math.random() * 3) + 3) * 360;
        const extraSpinsY = (Math.floor(Math.random() * 3) + 3) * 360;
        const finalX = targetRotations[value].x + extraSpinsX;
        const finalY = targetRotations[value].y + extraSpinsY;

        setTimeout(() => {
            scene.classList.add('animate-in');
            if (k < 1) scene.style.transform = 'scale(' + k + ')';   // the stylesheet scales a die up to 1; shrink it to k instead
            cube.style.transform = `rotateX(${finalX}deg) rotateY(${finalY}deg)`;
        }, 50);
    });

    // Close the window by itself once the dice have landed (a little longer when there is a caption to read).
    diceDismissalTimer = setTimeout(() => {
        modal.style.display = 'none';
        container.innerHTML = '';
        container.style.gap = container.style.width = container.style.padding = container.style.minHeight = '';
        cap.textContent = '';
        diceDismissalTimer = null;
    }, caption ? 6000 : 4500);
}


/* Shows each collision roll the server reports exactly once, one after another. */
let seenCollisionRolls = null;          // ids already shown; null until the first poll after the page loads
let collisionRollQueue = [];
let collisionRollBusy = false;

function showCollisionRolls(rolls) {
    if (!Array.isArray(rolls)) return;
    if (seenCollisionRolls === null) {                         // first poll after a (re)load: remember what already happened, replay nothing
        seenCollisionRolls = new Set(rolls.map((r) => r.id));
        return;
    }
    rolls.forEach((r) => {
        if (!seenCollisionRolls.has(r.id)) {
            seenCollisionRolls.add(r.id);
            collisionRollQueue.push(r);
        }
    });
    playNextCollisionRoll();
}

function playNextCollisionRoll() {
    if (collisionRollBusy || collisionRollQueue.length === 0) return;
    collisionRollBusy = true;
    const r = collisionRollQueue.shift();
    rollDice(r.rolls, r.caption);
    setTimeout(() => {                                         // wait for this roll's window to close before the next
        collisionRollBusy = false;
        playNextCollisionRoll();
    }, 6300);
}
