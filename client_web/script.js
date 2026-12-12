const url = "http://localhost:5002/ask";

const form = document.getElementById("ask-form");
const input = document.getElementById("question");
const sendButton = document.getElementById("send");
const messages = document.getElementById("messages");

function addBubble(text, type) {
  const bubble = document.createElement("div");
  bubble.className = "bubble " + type;
  bubble.textContent = text;
  messages.appendChild(bubble);
  messages.scrollTop = messages.scrollHeight;
  return bubble;
}

async function ask(question) {
  addBubble(question, "user");
  const answer = addBubble("Thinking...", "bot loading");
  sendButton.disabled = true;

  try {
    const response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: question }),
    });

    if (!response.ok) {
      throw new Error();
    }

    const data = await response.json();
    answer.textContent = data.answer;
    answer.className = "bubble bot";
  } catch (error) {
    answer.textContent = "Sorry, the assistant is not available right now. Please try again later.";
    answer.className = "bubble bot error";
  }

  sendButton.disabled = false;
}

form.addEventListener("submit", function (event) {
  event.preventDefault();
  const question = input.value.trim();
  if (question === "") {
    return;
  }
  input.value = "";
  ask(question);
});

document.querySelectorAll(".example").forEach(function (button) {
  button.addEventListener("click", function () {
    ask(button.textContent);
  });
});
