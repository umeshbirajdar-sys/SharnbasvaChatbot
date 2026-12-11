
/* =========================================
   SHARNBASVA UNIVERSITY AI CHATBOT
========================================= */

// HTML ELEMENTS

const chatMessages = document.getElementById("chatMessages");
const userInput = document.getElementById("userInput");
const sendButton = document.getElementById("sendButton");

let isSending = false;


// =========================================
// ADD CHAT MESSAGE
// =========================================

function addMessage(message, sender) {

    const messageDiv = document.createElement("div");

    messageDiv.classList.add("message");

    if (sender === "user") {

        messageDiv.classList.add("user-message");

        messageDiv.innerHTML = `
            <div class="message-content">
                <div class="message-bubble"></div>
                <small>You</small>
            </div>
        `;

    } else {

        messageDiv.classList.add("bot-message");

        messageDiv.innerHTML = `
            <div class="message-avatar">
                <i class="bi bi-robot"></i>
            </div>
            <div class="message-content">
                <div class="message-bubble"></div>
                <small>AI Assistant</small>
            </div>
        `;
    }

    messageDiv.querySelector(".message-bubble").textContent = message;

    chatMessages.appendChild(messageDiv);

    scrollToBottom();

    return messageDiv;
}


// =========================================
// AUTOMATIC SCROLL
// =========================================

function scrollToBottom() {

    chatMessages.scrollTo({
        top: chatMessages.scrollHeight,
        behavior: "smooth"
    });

}


// =========================================
// CSRF TOKEN
// =========================================

function getCSRFToken() {

    const tokenInput = document.querySelector(
        '#csrf-form input[name="csrfmiddlewaretoken"]'
    );

    return tokenInput ? tokenInput.value : "";

}


// =========================================
// SHOW INITIAL MESSAGE
// =========================================

function showWelcomeMessage() {

    chatMessages.innerHTML = "";

    addMessage(
        "Hello! Welcome to Sharnbasva University. I am your university assistant. How can I help you today?",
        "bot"
    );

}


// =========================================
// TYPING INDICATOR
// =========================================

function showTypingIndicator() {

    const typingDiv = document.createElement("div");

    typingDiv.classList.add("message", "typing-message");

    typingDiv.id = "typingIndicator";

    typingDiv.innerHTML = `
        <div class="message-avatar">
            <i class="bi bi-robot"></i>
        </div>

        <div class="message-content">
            <div class="message-bubble">
                AI Assistant is typing
                <span class="typing-dots">
                    <span>.</span>
                    <span>.</span>
                    <span>.</span>
                </span>
            </div>
            <small>AI Assistant</small>
        </div>
    `;

    chatMessages.appendChild(typingDiv);

    scrollToBottom();

}


// =========================================
// REMOVE TYPING INDICATOR
// =========================================

function removeTypingIndicator() {

    const indicator = document.getElementById("typingIndicator");

    if (indicator) {
        indicator.remove();
    }

}


// =========================================
// SEND MESSAGE TO DJANGO API
// =========================================

async function sendMessage() {

    if (isSending) return;

    const message = userInput.value.trim();

    if (!message) return;

    addMessage(message, "user");

    userInput.value = "";

    isSending = true;

    sendButton.disabled = true;

    sendButton.textContent = "Sending...";

    showTypingIndicator();

    try {

        const response = await fetch("/chat-api/", {

            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCSRFToken()
            },

            body: JSON.stringify({
                message: message
            })

        });

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.answer || "Unable to process your request."
            );

        }

        if (data.answer) {

            addMessage(data.answer, "bot");

        } else {

            addMessage(
                "Please try asking your question again.",
                "bot"
            );

        }

    }

    catch (error) {

        console.error("Chatbot Error:", error);

        addMessage(
            "Unable to connect to the university assistant. Please try again.",
            "bot"
        );

    }

    finally {

        removeTypingIndicator();

        isSending = false;

        sendButton.disabled = false;

        sendButton.innerHTML = '<i class="bi bi-send-fill"></i>';

        userInput.focus();

    }

}


// =========================================
// SUGGESTED QUESTIONS
// =========================================

function sendSuggestion(question) {

    if (isSending) return;

    userInput.value = question;

    sendMessage();

}


// =========================================
// LOAD CHAT HISTORY
// =========================================

async function loadChatHistory() {

    const historyList = document.getElementById("historyList");

    const modalElement = document.getElementById("chatHistoryModal");

    if (!historyList || !modalElement) {
        console.error("Chat history HTML elements not found.");
        return;
    }

    const modal = bootstrap.Modal.getOrCreateInstance(modalElement);

    modal.show();

    historyList.innerHTML = `
        <p class="text-center text-muted">
            <span class="spinner-border spinner-border-sm me-2"></span>
            Loading conversations...
        </p>
    `;

    try {

        const response = await fetch("/chat-history/", {
            method: "GET",
            headers: {
                "X-Requested-With": "XMLHttpRequest"
            }
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error("Unable to load chat history.");
        }

        historyList.innerHTML = "";

        if (!data.history || data.history.length === 0) {

            historyList.innerHTML = `
                <div class="text-center text-muted py-4">
                    <i class="bi bi-chat-square-text fs-1"></i>
                    <p class="mt-2">No previous conversations found.</p>
                </div>
            `;

            return;
        }

        data.history.forEach((chat, index) => {

            const historyItem = document.createElement("button");

            historyItem.type = "button";

            historyItem.className =
                "list-group-item list-group-item-action text-start mb-2 rounded border";

            const question = document.createElement("strong");

            question.textContent = chat.question;

            const date = document.createElement("small");

            date.className = "d-block text-muted mt-1";

            date.textContent = chat.created_at || "";

            historyItem.appendChild(question);
            historyItem.appendChild(date);

            historyItem.addEventListener("click", function() {

                openPreviousChat(chat);

                modal.hide();

            });

            historyList.appendChild(historyItem);

        });

    }

    catch (error) {

        console.error("History Error:", error);

        historyList.innerHTML = `
            <p class="text-danger text-center">
                Unable to load chat history. Please try again.
            </p>
        `;

    }

}


// =========================================
// OPEN PREVIOUS CONVERSATION
// =========================================

function openPreviousChat(chat) {

    chatMessages.innerHTML = "";

    addMessage(chat.question, "user");

    addMessage(chat.answer, "bot");

}


// =========================================
// START NEW CHAT
// =========================================

async function startNewChat() {

    if (isSending) return;

    const confirmed = confirm(
        "Start a new conversation? Your previous conversations will remain saved in Chat History."
    );

    if (!confirmed) return;

    try {

        const response = await fetch("/new-chat/", {

            method: "POST",

            headers: {
                "X-CSRFToken": getCSRFToken(),
                "Content-Type": "application/json"
            },

            body: JSON.stringify({})

        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error("Unable to start a new conversation.");
        }

        showWelcomeMessage();

        userInput.value = "";

    }

    catch (error) {

        console.error("New Chat Error:", error);

        alert("Unable to start a new chat. Please try again.");

    }

}


// =========================================
// ENTER KEY SUPPORT
// =========================================

userInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        sendMessage();

    }

});


// =========================================
// INITIALIZATION
// =========================================

console.log(
    "Sharnbasva University AI Chatbot Loaded Successfully!"
);
