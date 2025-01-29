const commentsModal = document.getElementById('comments-modal')
if (commentsModal) {
  commentsModal.addEventListener('show.bs.modal', event => {
    const button = event.relatedTarget;
    const post_id = button.getAttribute('data-bs-post');
    const modalTitle = commentsModal.querySelector('.modal-title');
    document.getElementById("new-comment-form").setAttribute('data-bs-post', post_id)
    modalTitle.textContent = `Comments for Post # ${post_id}`
  })
}

document.getElementById("new-comment-form").addEventListener("submit", function(event) {
    event.preventDefault();
    const commentContainer = commentsModal.querySelector('.modal-body');
    const post_id = this.getAttribute('data-bs-post')

    let formData = new FormData(this);

    fetch(`/posts/${post_id}/comments/create/`, {
        method: "POST",
        body: formData
    })
    .then(response => response.text())
    .then(commentHtml => {
        commentContainer.insertAdjacentHTML("beforeend", commentHtml);
    })
    .catch(error => console.error("Error:", error));
});

document.querySelectorAll('.like').forEach(element => {
    element.addEventListener('click', function() {
        const likes_count_span = this.querySelector('span');
        const post_id = this.getAttribute('data-post')
        const csrfToken = this.getAttribute('data-token')
        let url = `/posts/${post_id}/like/delete/`
        if (this.classList.contains('active')) {
            url = `/posts/${post_id}/like/create/`
        }

        fetch(url, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrfToken
            },
        })
        .then(response => response.json())
        .then(data => {
            likes_count_span.textContent = data.likes_count;
        })
        .catch(error => console.error('Error:', error));
        });
});
