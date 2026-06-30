const API_BASE_URL = "http://127.0.0.1:8000";

const messagesContainer = document.getElementById("messages");
const messageInput = document.getElementById("message-input");
const chatForm = document.getElementById("chat-form");
const sendButton = document.getElementById("send-button");
const typingIndicator = document.getElementById("typing-indicator");
const clearButton = document.getElementById("clear-button");
const exportButton = document.getElementById("export-button");
const themeToggle = document.getElementById("theme-toggle");
const toast = document.getElementById("toast");

const state = {
  messages: [],
  darkMode: localStorage.getItem("chatbot-dark-mode") === "true",
};

function showNotification(message) {
  toast.textContent = message;
  toast.classList.add("show");
  window.clearTimeout(showNotification.timeoutId);
  showNotification.timeoutId = window.setTimeout(() => {
    toast.classList.remove("show");
  }, 2500);
}

function applyTheme() {
  document.body.classList.toggle("dark", state.darkMode);
  themeToggle.textContent = state.darkMode ? "☀️" : "🌙";
}

function scrollToBottom() {
  messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function appendMessage(text, sender, timestamp = new Date().toISOString(), options = {}) {
  const row = document.createElement("div");
  row.className = `message-row ${sender}`;

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.textContent = text;

  const meta = document.createElement("div");
  meta.className = "message-meta";
  const timeLabel = document.createElement("span");
  timeLabel.textContent = formatTime(timestamp);

  const actions = document.createElement("div");
  if (sender === "bot") {
    const copyButton = document.createElement("button");
    copyButton.className = "copy-btn";
    copyButton.textContent = "Copy";
    copyButton.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(text);
        showNotification("Response copied to clipboard.");
      } catch {
        showNotification("Copy failed. Please try again.");
      }
    });
    actions.appendChild(copyButton);
  }

  meta.appendChild(timeLabel);
  meta.appendChild(actions);
  bubble.appendChild(meta);
  row.appendChild(bubble);
  messagesContainer.appendChild(row);

  state.messages.push({ text, sender, timestamp, options });
  scrollToBottom();
}

function formatTime(timestamp) {
  const date = new Date(timestamp);
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function showTyping() {
  typingIndicator.classList.remove("hidden");
  scrollToBottom();
}

function hideTyping() {
  typingIndicator.classList.add("hidden");
}

async function sendMessage() {
  const message = messageInput.value.trim();
  if (!message) {
    showNotification("Please type a message before sending.");
    return;
  }

  appendMessage(message, "user", new Date().toISOString());
  messageInput.value = "";
  showTyping();
  sendButton.disabled = true;

  try {
    const response = await fetch(`${API_BASE_URL}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Unable to send the message.");
    }

    hideTyping();
    appendMessage(data.reply, "bot", new Date().toISOString());
  } catch (error) {
    hideTyping();
    appendMessage(
      "Sorry, I couldn't connect to the assistant right now. Please try again in a moment.",
      "bot",
      new Date().toISOString()
    );
    showNotification(error.message || "Request failed.");
  } finally {
    sendButton.disabled = false;
    messageInput.focus();
  }
}

async function loadHistory() {
  try {
    const response = await fetch(`${API_BASE_URL}/history`);
    if (!response.ok) {
      throw new Error("Unable to load chat history.");
    }

    const history = await response.json();
    messagesContainer.innerHTML = "";
    state.messages = [];

    if (!history.length) {
      appendMessage(
        "Hello! I’m your AI support assistant. Ask me about working hours, refunds, shipping, order tracking, or account help.",
        "bot",
        new Date().toISOString()
      );
      return;
    }

    history.forEach((entry) => {
      appendMessage(entry.user_message, "user", entry.timestamp);
      appendMessage(entry.bot_response, "bot", entry.timestamp);
    });
  } catch (error) {
    showNotification(error.message || "History could not be loaded.");
  }
}

async function clearHistory() {
  const confirmed = window.confirm("Clear the current chat history?");
  if (!confirmed) {
    return;
  }

  try {
    const response = await fetch(`${API_BASE_URL}/history`, { method: "DELETE" });
    if (!response.ok) {
      throw new Error("Unable to clear the history.");
    }

    messagesContainer.innerHTML = "";
    state.messages = [];
    appendMessage("The conversation has been cleared. Ask a new question to continue.", "bot", new Date().toISOString());
    showNotification("Chat history cleared.");
  } catch (error) {
    showNotification(error.message || "Could not clear history.");
  }
}

function exportConversation() {
  if (!state.messages.length) {
    showNotification("There is nothing to export yet.");
    return;
  }

  const content = state.messages
    .map((message) => `${message.sender.toUpperCase()} [${formatTime(message.timestamp)}]: ${message.text}`)
    .join("\n\n");

  const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "chatbot-conversation.txt";
  link.click();
  URL.revokeObjectURL(url);
  showNotification("Conversation exported as text.");
}

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage();
});

messageInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendMessage();
  }
});

clearButton.addEventListener("click", clearHistory);
exportButton.addEventListener("click", exportConversation);
themeToggle.addEventListener("click", () => {
  state.darkMode = !state.darkMode;
  localStorage.setItem("chatbot-dark-mode", String(state.darkMode));
  applyTheme();
  showNotification(state.darkMode ? "Dark mode enabled." : "Light mode enabled.");
});

applyTheme();
loadHistory();
