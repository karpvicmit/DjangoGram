
const form = document.querySelector('form');

form.addEventListener('submit', (event) => {
    const messageInput = document.querySelector('textarea[name="content"]');
    const messageContent = messageInput.value.trim();
    const recipient_id = this.getAttribute('data-recipient-id')
    if (messageContent.length === 0) return;

    fetch(`{% url 'create_message' ${recipient_id} %}`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            content: messageContent
        })
    })
    .then(response => response.json())
    .then(data => {
        let chatBox = document.getElementById('chat-box');
        let newMessage = `<div><strong>You:</strong> ${data.content} <small style="color: gray;">${data.created_at}</small></div>`;
        chatBox.innerHTML += newMessage;
        messageInput.value = "";
        chatBox.scrollTop = chatBox.scrollHeight;
    });
});