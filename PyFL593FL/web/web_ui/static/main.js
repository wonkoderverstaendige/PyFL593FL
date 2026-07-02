const POLL_INTERVAL_MS = 250;
const MAX_MA = 250;
const MAX_MW = 250;
const state = {
    socket: null,
    pollTimer: null,
    remoteEnabled: false,
};

function wsUrl() {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    return `${protocol}//${window.location.host}/chatsocket`;
}

function requestId() {
    if (window.crypto && window.crypto.randomUUID) {
        return window.crypto.randomUUID();
    }
    return `req-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

function appendLog(line) {
    const out = document.getElementById("event-log");
    const now = new Date().toLocaleTimeString();
    out.textContent = `[${now}] ${line}\n` + out.textContent;
}

function setConnectionState(kind, text) {
    const node = document.getElementById("conn-state");
    node.className = `pill ${kind}`;
    node.textContent = text;
}

function sendCommand(command) {
    if (!state.socket || state.socket.readyState !== WebSocket.OPEN) {
        appendLog(`not sent (offline): ${command}`);
        return;
    }
    const payload = {
        type: "command",
        id: requestId(),
        payload: {
            command: command,
        },
    };
    state.socket.send(JSON.stringify(payload));
}

function setFlag(name, isOn) {
    const el = document.getElementById(`flag-${name}`);
    if (!el) {
        return;
    }
    el.classList.remove("on", "off");
    el.classList.add(isOn ? "on" : "off");
}

function setMeasurement(channel, field, value) {
    const el = document.getElementById(`ch${channel}-${field}`);
    if (el) {
        el.textContent = value;
    }
}

function clampPercent(value, maxValue) {
    const numeric = Number(value);
    if (Number.isNaN(numeric) || maxValue <= 0) {
        return 0;
    }
    return Math.max(0, Math.min(100, (numeric / maxValue) * 100));
}

function setLiveValue(channel, field, text) {
    const el = document.getElementById(`ch${channel}-${field}-live`);
    if (el) {
        el.textContent = text;
    }
}

function setMeter(channel, field, value, maxValue) {
    const bar = document.getElementById(`ch${channel}-${field}-bar`);
    if (bar) {
        bar.style.width = `${clampPercent(value, maxValue).toFixed(1)}%`;
    }
}

function maybeUpdateSlider(channel, field, value) {
    const slider = document.getElementById(`ch${channel}-${field}-slider`);
    const spin = document.getElementById(`ch${channel}-${field}-spin`);
    if (!slider) {
        return;
    }
    const sliderFocused = document.activeElement === slider;
    const spinFocused = spin && document.activeElement === spin;
    if (!sliderFocused && !spinFocused) {
        slider.value = String(value);
        if (spin) {
            spin.value = String(value);
        }
    }
}

function parseAlarmFlags(flagData) {
    const raw = String(flagData || "").padEnd(4, "0");
    const flags = {
        out: raw[0] === "1",
        xen: raw[1] === "1",
        len: raw[2] === "1",
        ren: raw[3] === "1",
    };
    state.remoteEnabled = flags.ren;
    setFlag("out", flags.out);
    setFlag("xen", flags.xen);
    setFlag("len", flags.len);
    setFlag("ren", flags.ren);
}

function applyPacket(packet) {
    if (!packet) {
        return;
    }
    const opCode = Number(packet.op_code);
    const channel = Number(packet.channel);
    const data = packet.data;

    switch (opCode) {
        case 0x10:
            parseAlarmFlags(data);
            break;
        case 0x11:
            setMeasurement(channel, "setpoint", `${Number(data).toFixed(1)} mA`);
            setLiveValue(channel, "setpoint", `${Number(data).toFixed(1)} mA`);
            maybeUpdateSlider(channel, "setpoint", Number(data).toFixed(1));
            break;
        case 0x12:
            setMeasurement(channel, "limit", `${Number(data).toFixed(1)} mA`);
            setLiveValue(channel, "limit", `${Number(data).toFixed(1)} mA`);
            maybeUpdateSlider(channel, "limit", Number(data).toFixed(1));
            break;
        case 0x15:
            setMeasurement(channel, "imon", `${Number(data).toFixed(1)} mA`);
            setLiveValue(channel, "imon", `${Number(data).toFixed(1)} mA`);
            setMeter(channel, "imon", Number(data), MAX_MA);
            break;
        case 0x16:
            setMeasurement(channel, "pmon", `${Number(data).toFixed(1)} mW`);
            setLiveValue(channel, "pmon", `${Number(data).toFixed(1)} mW`);
            setMeter(channel, "pmon", Number(data), MAX_MW);
            break;
        default:
            break;
    }
}

function handleMessage(event) {
    try {
        const message = JSON.parse(event.data);
        if (message.type !== "response") {
            return;
        }

        if (!message.ok) {
            const text = message.error ? message.error.message : "unknown error";
            appendLog(`error: ${text}`);
            return;
        }

        const packet = message.payload || message.response;
        if (packet) {
            applyPacket(packet);
            appendLog(`${packet.channel} ${packet.op_type} ${packet.op_code} ${packet.data}`);
        }
    } catch (error) {
        appendLog(`message parse failure: ${error}`);
    }
}

function pollDevice() {
    sendCommand("STATUS READ ALARM");
    for (let channel = 1; channel <= 2; channel += 1) {
        sendCommand(`LD${channel} READ SETPOINT`);
        sendCommand(`LD${channel} READ LIMIT`);
        sendCommand(`LD${channel} READ IMON`);
        sendCommand(`LD${channel} READ PMON`);
    }
}

function connectSocket() {
    state.socket = new WebSocket(wsUrl());

    state.socket.onopen = () => {
        setConnectionState("ok", "connected");
        appendLog("websocket connected");
        if (state.pollTimer) {
            window.clearInterval(state.pollTimer);
        }
        pollDevice();
        state.pollTimer = window.setInterval(pollDevice, POLL_INTERVAL_MS);
    };

    state.socket.onmessage = handleMessage;

    state.socket.onclose = () => {
        setConnectionState("bad", "disconnected");
        appendLog("websocket disconnected, retrying");
        if (state.pollTimer) {
            window.clearInterval(state.pollTimer);
            state.pollTimer = null;
        }
        window.setTimeout(connectSocket, 1000);
    };

    state.socket.onerror = (error) => {
        appendLog(`socket error: ${error}`);
    };
}

function writeValue(channel, kind) {
    const slider = document.getElementById(`ch${channel}-${kind}-slider`);
    const spin = document.getElementById(`ch${channel}-${kind}-spin`);
    const value = Number(spin ? spin.value : slider.value);
    if (Number.isNaN(value) || value < 0) {
        appendLog(`invalid ${kind} value for channel ${channel}`);
        return;
    }
    sendCommand(`LD${channel} WRITE ${kind.toUpperCase()} ${value.toFixed(3)}`);
}

function wireSliders() {
    for (let channel = 1; channel <= 2; channel += 1) {
        ["setpoint", "limit"].forEach((field) => {
            const slider = document.getElementById(`ch${channel}-${field}-slider`);
            const spin = document.getElementById(`ch${channel}-${field}-spin`);

            const updateLive = (v) => {
                const val = Number(v).toFixed(0);
                setLiveValue(channel, field, `${val} mA`);
            };

            slider.addEventListener("input", () => {
                spin.value = slider.value;
                updateLive(slider.value);
            });

            spin.addEventListener("input", () => {
                const v = Math.max(0, Math.min(250, Number(spin.value) || 0));
                slider.value = String(v);
                updateLive(v);
            });

            updateLive(slider.value);
        });
    }
}

function wireUi() {
    document.getElementById("ren-toggle").addEventListener("click", () => {
        const value = state.remoteEnabled ? "0" : "1";
        sendCommand(`STATUS WRITE ENABLE ${value}`);
    });

    document.querySelectorAll("button[data-action]").forEach((btn) => {
        btn.addEventListener("click", () => {
            const kind = btn.dataset.action;
            const channel = Number(btn.dataset.channel);
            writeValue(channel, kind);
        });
    });

    wireSliders();

    const commandForm = document.getElementById("command-form");
    const commandInput = document.getElementById("command-input");
    commandForm.addEventListener("submit", (event) => {
        event.preventDefault();
        const command = commandInput.value.trim();
        if (!command) {
            return;
        }
        sendCommand(command);
        commandInput.value = "";
    });
}

window.addEventListener("DOMContentLoaded", () => {
    wireUi();
    setConnectionState("warning", "connecting");
    connectSocket();
});