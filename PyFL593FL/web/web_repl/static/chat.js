let socket = null;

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

function setConnectionState(kind, text) {
    const node = document.getElementById("conn-state");
    node.className = `pill ${kind}`;
    node.textContent = text;
}

function addLine(text, kind) {
    const line = document.createElement("p");
    line.className = `line ${kind || ""}`.trim();
    line.textContent = text;
    const inbox = document.getElementById("inbox");
    inbox.prepend(line);
}

function sendCommand(command) {
    if (!socket || socket.readyState !== WebSocket.OPEN) {
        addLine(`offline: ${command}`, "error");
        return;
    }
    const payload = {
        type: "command",
        id: requestId(),
        payload: {
            command: command,
        },
    };
    socket.send(JSON.stringify(payload));
}

function connect() {
    socket = new WebSocket(wsUrl());

    socket.onopen = () => {
        setConnectionState("ok", "connected");
        addLine("connected", "ok");
    };

    socket.onclose = () => {
        setConnectionState("bad", "disconnected");
        addLine("disconnected, retrying", "error");
        window.setTimeout(connect, 1000);
    };

    socket.onmessage = (event) => {
        try {
            const message = JSON.parse(event.data);
            if (message.type !== "response") {
                return;
            }
            if (!message.ok) {
                const text = message.error ? message.error.message : "unknown error";
                addLine(`error: ${text}`, "error");
                return;
            }
            const payload = message.payload || message.response;
            addLine(JSON.stringify(payload), "ok");
        } catch (error) {
            addLine(`parse error: ${error}`, "error");
        }
    };
}

window.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("messageform");
    const input = document.getElementById("message");

    form.addEventListener("submit", (event) => {
        event.preventDefault();
        const command = input.value.trim();
        if (!command) {
            return;
        }
        sendCommand(command);
        input.value = "";
        input.focus();
    });

    setConnectionState("warning", "connecting");
    connect();
    input.focus();
});