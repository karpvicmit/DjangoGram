
function showComment(el) {
    const comment_modal_id = el.getAttribute('data-bs-target')
    const comment_modal = document.querySelector(comment_modal_id);
    const url = el.getAttribute('data-url');
    const csrfToken = el.getAttribute('data-token');
    const modalContent = comment_modal.querySelector('.modal-content');

    fetch(url, {
        method: 'GET',
        headers: {
            'X-CSRFToken': csrfToken
        },
    })
    .then(response => response.text())
    .then(data => {
        modalContent.innerHTML = data;
    })
    .catch(error => console.error('Error:', error));
}

function changeLike(el) {
    const csrfToken = el.getAttribute('data-token');
    const item_name = el.getAttribute('data-item-name');
    const item_id = el.getAttribute('data-item-id');
    const likes_count_span = document.getElementById(`${item_name}-${item_id}-like-count`);

    let url = `/${item_name}/${item_id}/like/delete/`

    if (el.checked){
        url = `/${item_name}/${item_id}/like/create/`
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
}

function makeComment(event, form) {
    event.preventDefault();

    const url = form.getAttribute('data-url');
    const btnClose = document.querySelector('.back-to-comment-feed')

    fetch(url, {
        method: 'POST',
        body: new FormData(form)
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`Error: ${response.status}`);
        }
        return response.json();
    })
    .catch(error => console.error('Error:', error));

    btnClose.click();

}
