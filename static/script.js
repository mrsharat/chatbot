let isSending = false;

async function sendMessage() {

    const input = document.getElementById("message");
    const chatBox = document.getElementById("chat-box");
    const sendButton = document.querySelector(".send-button");

    const message = input.value.trim();

    if (message === "" || isSending) {
        return;
    }

    isSending = true;
    sendButton.disabled = true;

    // Display user message

    const userMessage = document.createElement("div");

    userMessage.className = "user-message";
    userMessage.textContent = message;

    chatBox.appendChild(userMessage);

    input.value = "";

    // Typing animation

    const typing = document.createElement("div");

    typing.className = "bot-message typing";
    typing.textContent = "Assistant is typing...";

    chatBox.appendChild(typing);

    chatBox.scrollTop = chatBox.scrollHeight;

    try {

        const response = await fetch("/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });

        const data = await response.json();

        typing.remove();

        // Display chatbot reply

        const botMessage = document.createElement("div");

        botMessage.className = "bot-message";
        botMessage.textContent = data.reply;

        chatBox.appendChild(botMessage);

        // Display timetable image

        if (data.image) {

            const image = document.createElement("img");

            image.className = "timetable-image";
            image.alt = "College Weekly Timetable";

            image.onclick = function () {

                window.open(data.image, "_blank", "noopener");

            };

            image.onload = function () {

                chatBox.scrollTop = chatBox.scrollHeight;

            };

            image.src = data.image;

            chatBox.appendChild(image);

        }

    } catch (error) {

        typing.remove();

        const errorMessage = document.createElement("div");

        errorMessage.className = "bot-message";

        errorMessage.textContent =
            "Unable to connect to server. Please try again.";

        chatBox.appendChild(errorMessage);

    } finally {

        isSending = false;
        sendButton.disabled = false;

        chatBox.scrollTop = chatBox.scrollHeight;

        input.focus();

    }

}

// Suggested question buttons

function quickAsk(question) {

    document.getElementById("message").value = question;

    sendMessage();

}

// Clear conversation

function clearChat() {

    if (!isSending) {
        location.reload();
    }

}

// Send message using Enter key

document.getElementById("message")
    .addEventListener("keydown", function (event) {

        if (event.key === "Enter") {

            sendMessage();

        }

    });