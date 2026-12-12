const url = "http://localhost:5002/ask";

const form = document.getElementById("ask-form");
const input = document.getElementById("question");
const sendButton = document.getElementById("send");
const messages = document.getElementById("messages");
const examples = document.querySelectorAll(".example");

let busy = false;

function setBusy(value) {
  // Lock every way of asking while the answer is loading
  busy = value;
  sendButton.disabled = value;
  input.disabled = value;
  examples.forEach(function (button) {
    button.disabled = value;
  });
}

function addBubble(text, type) {
  const bubble = document.createElement("div");
  bubble.className = "bubble " + type;
  bubble.textContent = text;
  messages.appendChild(bubble);
  messages.scrollTop = messages.scrollHeight;
  return bubble;
}

function formatAnswer(text) {
  // Escape HTML first, so the answer cannot add tags to the page
  const safe = text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  return safe
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>") // **bold** -> bold
    .replace(/^\s*[*-]\s+/gm, "• ")                     // "* item" or "- item" -> bullet
    .replace(/\*/g, "");                                 // remove any leftover *
}

async function ask(question) {
  if (busy) {
    return;
  }
  setBusy(true);
  addBubble(question, "user");
  const answer = addBubble("Thinking...", "bot loading");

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
    answer.innerHTML = formatAnswer(data.answer);
    answer.className = "bubble bot";
  } catch (error) {
    answer.textContent = "Sorry, the assistant is not available right now. Please try again later.";
    answer.className = "bubble bot error";
  }

  setBusy(false);
  input.focus();
}

form.addEventListener("submit", function (event) {
  event.preventDefault();
  const question = input.value.trim();
  if (question === "" || busy) {
    return;
  }
  input.value = "";
  ask(question);
});

examples.forEach(function (button) {
  button.addEventListener("click", function () {
    ask(button.textContent);
  });
});
