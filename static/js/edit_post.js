
// POST IMAGES

const imageContainer = document.getElementById('post-image-container');
const addImageBtn = document.getElementById('add-image-btn');

const form = document.querySelector('form');

if (form) {
    form.addEventListener('submit', (event) => {
        const post_image_forms = imageContainer.querySelectorAll('input[name="image_url"]');

        post_image_forms.forEach((post_image_form, index) => {
            post_image_form.setAttribute('name', `post_image-${index}-image_url`);
        });

        const postImageTotalFormsInput = document.querySelector('#id_post_image-TOTAL_FORMS');
        if (postImageTotalFormsInput) {
            postImageTotalFormsInput.value = post_image_forms.length;
        }
    });
}

addImageBtn.addEventListener('click', addPostImage);

function addPostImage() {
    fetch("/posts/image/create/")
        .then(response => response.text())
        .then(htmlStr => {
            imageContainer.insertAdjacentHTML("beforeend", htmlStr);
        })
        .catch(error => {
            console.error("Error loading empty form:", error);
        });
}

imageContainer.addEventListener('click', function(event) {
    if (event.target.id === 'delete-btn') {
        const card = event.target.closest('.post-image-form');
        const checkBoxDelete = card.querySelector('input[type="checkbox"]')
        if (checkBoxDelete) {
            checkBoxDelete.checked = true;
            card.classList.add('hide');
        }else {
            card.remove();
        }
    }
});
