const url = "http://localhost:5002/ask";

async function ask(event) {
  event.preventDefault();

  const question = document.getElementById("question").value;
  const answer = document.getElementById("answer");
  answer.textContent = "Loading...";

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
  } catch (error) {
    answer.textContent = "Sorry, the service is not available right now.";
  }
}

document.getElementById("ask-form").addEventListener("submit", ask);
