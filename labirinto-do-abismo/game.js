const WALL = "#";
const FLOOR = ".";
const PLAYER = "@";
const EXIT = ">";

const VISION_RADIUS = 3;
const ABILITY_DURATION = 5;
const ABILITY_COOLDOWN = 5;

const boardEl = document.querySelector("#board");
const setupPanel = document.querySelector("#setupPanel");
const messageEl = document.querySelector("#message");
const abilityText = document.querySelector("#abilityText");
const difficultyLabel = document.querySelector("#difficultyLabel");
const roomsLabel = document.querySelector("#roomsLabel");
const stepsLabel = document.querySelector("#stepsLabel");

let state = null;

function configForMode(mode) {
  if (mode === 1) return { height: 10, width: 15, rooms: 4, label: "Facil" };
  if (mode === 2) return { height: 15, width: 25, rooms: 7, label: "Medio" };
  return { height: 20, width: 35, rooms: 10, label: "Dificil" };
}

function keyOf(position) {
  return `${position.row},${position.col}`;
}

function samePosition(a, b) {
  return a.row === b.row && a.col === b.col;
}

function createMap(height, width) {
  return Array.from({ length: height }, () => Array.from({ length: width }, () => WALL));
}

function createRoom(map, rowCenter, colCenter) {
  for (let row = rowCenter - 1; row <= rowCenter + 1; row += 1) {
    for (let col = colCenter - 1; col <= colCenter + 1; col += 1) {
      map[row][col] = FLOOR;
    }
  }
}

function createCorridor(map, currentRoom, nextRoom) {
  let row = currentRoom.row;
  let col = currentRoom.col;

  while (row !== nextRoom.row) {
    map[row][col] = FLOOR;
    row += row < nextRoom.row ? 1 : -1;
  }

  while (col !== nextRoom.col) {
    map[row][col] = FLOOR;
    col += col < nextRoom.col ? 1 : -1;
  }

  map[row][col] = FLOOR;
}

function getNeighbors(map, position) {
  const moves = [
    { row: -1, col: 0 },
    { row: 1, col: 0 },
    { row: 0, col: -1 },
    { row: 0, col: 1 },
  ];

  return moves
    .map((move) => ({ row: position.row + move.row, col: position.col + move.col }))
    .filter((next) => (
      next.row >= 0
      && next.row < map.length
      && next.col >= 0
      && next.col < map[0].length
      && map[next.row][next.col] !== WALL
    ));
}

function calculateDistances(map, origin) {
  const queue = [origin];
  const distances = new Map([[keyOf(origin), 0]]);

  while (queue.length > 0) {
    const current = queue.shift();
    const currentDistance = distances.get(keyOf(current));

    for (const neighbor of getNeighbors(map, current)) {
      const neighborKey = keyOf(neighbor);

      if (!distances.has(neighborKey)) {
        distances.set(neighborKey, currentDistance + 1);
        queue.push(neighbor);
      }
    }
  }

  return distances;
}

function findDungeonDiameter(map) {
  const walkable = [];

  for (let row = 0; row < map.length; row += 1) {
    for (let col = 0; col < map[row].length; col += 1) {
      if (map[row][col] === FLOOR) {
        walkable.push({ row, col });
      }
    }
  }

  let bestDistance = -1;
  let start = walkable[0];
  let end = walkable[0];

  for (const origin of walkable) {
    const distances = calculateDistances(map, origin);

    for (const destination of walkable) {
      const distance = distances.get(keyOf(destination));

      if (distance > bestDistance) {
        bestDistance = distance;
        start = origin;
        end = destination;
      }
    }
  }

  return { start, end, distance: bestDistance };
}

function generateDungeon(config) {
  const map = createMap(config.height, config.width);
  const rooms = [];

  while (rooms.length < config.rooms) {
    const room = {
      row: randomInt(2, config.height - 3),
      col: randomInt(2, config.width - 3),
    };

    if (!rooms.some((existing) => samePosition(existing, room))) {
      createRoom(map, room.row, room.col);
      rooms.push(room);
    }
  }

  for (let index = 1; index < rooms.length; index += 1) {
    createCorridor(map, rooms[index - 1], rooms[index]);
  }

  const diameter = findDungeonDiameter(map);
  map[diameter.start.row][diameter.start.col] = PLAYER;
  map[diameter.end.row][diameter.end.col] = EXIT;

  return {
    map,
    player: diameter.start,
    exit: diameter.end,
    diameter: diameter.distance,
  };
}

function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

function calculateVisibleArea(map, player, radius) {
  const queue = [{ position: player, distance: 0 }];
  const visible = new Set([keyOf(player)]);
  const visited = new Set([keyOf(player)]);
  const moves = [
    { row: -1, col: 0 },
    { row: 1, col: 0 },
    { row: 0, col: -1 },
    { row: 0, col: 1 },
  ];

  while (queue.length > 0) {
    const current = queue.shift();

    if (current.distance >= radius) continue;

    for (const move of moves) {
      const next = {
        row: current.position.row + move.row,
        col: current.position.col + move.col,
      };

      if (
        next.row < 0
        || next.row >= map.length
        || next.col < 0
        || next.col >= map[0].length
      ) {
        continue;
      }

      visible.add(keyOf(next));

      if (map[next.row][next.col] === WALL) continue;

      const nextKey = keyOf(next);

      if (!visited.has(nextKey)) {
        visited.add(nextKey);
        queue.push({ position: next, distance: current.distance + 1 });
      }
    }
  }

  return visible;
}

function render() {
  if (!state) return;

  const visible = calculateVisibleArea(state.map, state.player, VISION_RADIUS);
  boardEl.style.gridTemplateColumns = `repeat(${state.map[0].length}, minmax(0, 1fr))`;
  boardEl.innerHTML = "";

  for (let row = 0; row < state.map.length; row += 1) {
    for (let col = 0; col < state.map[row].length; col += 1) {
      const cell = document.createElement("span");
      const tile = state.map[row][col];
      const isVisible = visible.has(keyOf({ row, col }));

      cell.className = `cell ${isVisible ? "visible" : ""} ${classForTile(tile)}`;
      cell.textContent = labelForTile(tile, isVisible);
      boardEl.appendChild(cell);
    }
  }

  difficultyLabel.textContent = `Dificuldade: ${state.config.label}`;
  roomsLabel.textContent = `Salas: ${state.config.rooms}`;
  stepsLabel.textContent = `Passos: ${state.steps}`;
  abilityText.textContent = abilityStatus();
}

function classForTile(tile) {
  if (tile === WALL) return "wall";
  if (tile === PLAYER) return "player";
  if (tile === EXIT) return "exit";
  return "floor";
}

function labelForTile(tile, isVisible) {
  if (!isVisible) return "";
  if (tile === PLAYER) return "@";
  if (tile === EXIT) return ">";
  return "";
}

function abilityStatus() {
  if (!state) return "Escolha uma dificuldade para comecar.";

  if (state.abilitySteps > 0) {
    const distance = calculateDistances(state.map, state.player).get(keyOf(state.exit));
    return `ATIVA: saida a ${distance} passos. Restam ${state.abilitySteps} passos.`;
  }

  if (state.cooldownSteps > 0) {
    return `Recarregando: caminhe mais ${state.cooldownSteps} passos.`;
  }

  return "PRONTA: pressione E para sentir a saida.";
}

function startGame(mode) {
  const config = configForMode(mode);
  const dungeon = generateDungeon(config);

  state = {
    ...dungeon,
    config,
    steps: 0,
    abilitySteps: 0,
    cooldownSteps: 0,
    finished: false,
  };

  setupPanel.hidden = true;
  messageEl.textContent = "Encontre a saida do labirinto.";
  render();
}

function movePlayer(delta) {
  if (!state || state.finished) return;

  const next = {
    row: state.player.row + delta.row,
    col: state.player.col + delta.col,
  };

  const destination = state.map[next.row]?.[next.col];

  if (!destination || destination === WALL) {
    messageEl.textContent = "Existe uma parede nesse caminho!";
    return;
  }

  const foundExit = destination === EXIT;
  state.map[state.player.row][state.player.col] = FLOOR;
  state.map[next.row][next.col] = PLAYER;
  state.player = next;
  state.steps += 1;
  tickAbility();

  if (foundExit) {
    state.finished = true;
    messageEl.textContent = `Voce encontrou a saida em ${state.steps} passos. Diametro inicial: ${state.diameter}.`;
  } else {
    messageEl.textContent = "";
  }

  render();
}

function tickAbility() {
  if (state.abilitySteps > 0) {
    state.abilitySteps -= 1;

    if (state.abilitySteps === 0) {
      state.cooldownSteps = ABILITY_COOLDOWN;
    }
  } else if (state.cooldownSteps > 0) {
    state.cooldownSteps -= 1;
  }
}

function useAbility() {
  if (!state || state.finished) return;

  if (state.abilitySteps > 0) {
    messageEl.textContent = "O Sentido do Abismo ja esta ativo.";
  } else if (state.cooldownSteps > 0) {
    messageEl.textContent = `A habilidade ainda esta recarregando. Caminhe mais ${state.cooldownSteps} passos.`;
  } else {
    state.abilitySteps = ABILITY_DURATION;
    messageEl.textContent = "Voce sente a presenca da saida...";
  }

  render();
}

function resetGame() {
  if (state) {
    setupPanel.hidden = false;
    boardEl.innerHTML = "";
    messageEl.textContent = "";
    abilityText.textContent = "Escolha uma dificuldade para comecar.";
    difficultyLabel.textContent = "Dificuldade: -";
    roomsLabel.textContent = "Salas: -";
    stepsLabel.textContent = "Passos: 0";
    state = null;
  }
}

document.querySelectorAll("[data-mode]").forEach((button) => {
  button.addEventListener("click", () => startGame(Number(button.dataset.mode)));
});

document.querySelectorAll("[data-action]").forEach((button) => {
  button.addEventListener("click", () => {
    const action = button.dataset.action;
    if (action === "up") movePlayer({ row: -1, col: 0 });
    if (action === "down") movePlayer({ row: 1, col: 0 });
    if (action === "left") movePlayer({ row: 0, col: -1 });
    if (action === "right") movePlayer({ row: 0, col: 1 });
    if (action === "sense") useAbility();
    if (action === "reset") resetGame();
  });
});

window.addEventListener("keydown", (event) => {
  const key = event.key.toLowerCase();
  if (key === "w" || key === "arrowup") movePlayer({ row: -1, col: 0 });
  if (key === "s" || key === "arrowdown") movePlayer({ row: 1, col: 0 });
  if (key === "a" || key === "arrowleft") movePlayer({ row: 0, col: -1 });
  if (key === "d" || key === "arrowright") movePlayer({ row: 0, col: 1 });
  if (key === "e") useAbility();
});
