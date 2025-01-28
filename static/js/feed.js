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