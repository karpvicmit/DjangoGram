function changeSubscribe(btn) {
    const csrfToken = btn.getAttribute('data-token');
    const following_id = btn.getAttribute('data-following-id');

    let url = `/followings/${following_id}/delete/`

    if (btn.checked){
        url = `/followings/${following_id}/create/`
    }

    fetch(url, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrfToken
        },
    })
    .then(response => response.json())
    .then(data => {
        console.log(data)
    })
    .catch(error => console.error('Error:', error));
}