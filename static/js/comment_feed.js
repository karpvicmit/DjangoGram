document.querySelectorAll('.like').forEach(element => {
    element.addEventListener('click', function() {
        const likes_count_span = this.querySelector('span');
        const comment_id = this.getAttribute('data-comment')
        const csrfToken = this.getAttribute('data-token')
        let url = `/comments/${comment_id}/like/delete/`
        if (this.classList.contains('active')) {
            url = `/comments/${comment_id}/like/create/`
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
