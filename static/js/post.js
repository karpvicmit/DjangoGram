
// POST IMAGES

const imageContainer = document.getElementById('post-image-container');
const addImageBtn = document.getElementById('add-image-btn');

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
        const form = event.target.closest('.post-image-form');
        const checkBoxDelete = form.querySelector('input[type="checkbox"]')
        if (checkBoxDelete) {
            checkBoxDelete.checked = true;
            form.style.display = "none";
        }else {
            form.remove();
        }
    }
});

// POST TAGS

const tagContainer = document.getElementById('post-tag-container');
const addTagBtn = document.getElementById('add-tag-btn');

addTagBtn.addEventListener('click', function () {
    fetch("/posts/tag/create/")
        .then(response => response.text())
        .then(htmlStr => {
            tagContainer.insertAdjacentHTML("beforeend", htmlStr);
        })
        .catch(error => {
            console.error("Error loading empty form:", error);
        });
});

tagContainer.addEventListener('click', function(event) {
    if (event.target.id === 'delete-btn') {
        const form = event.target.closest('.post-tag-form');
        const checkBoxDelete = form.querySelector('input[type="checkbox"]')
        if (checkBoxDelete) {
            checkBoxDelete.checked = true;
            form.style.display = "none";
        }else {
            form.remove();
        }
    }
});

// FORM

const form = document.querySelector('form');

form.addEventListener('submit', (event) => {
    const post_image_forms = imageContainer.querySelectorAll('input[type="text"], input[type="file"]');

    post_image_forms.forEach((form, index) => {
        form.setAttribute('name', `post_image-${index}-image_url`);
    });

    const postImageTotalFormsInput = document.querySelector('#id_post_image-TOTAL_FORMS');
    if (postImageTotalFormsInput) {
        postImageTotalFormsInput.value = post_image_forms.length;
    }

    const post_tag_forms = tagContainer.querySelectorAll('input[type="text"]');

    post_tag_forms.forEach((form, index) => {
        form.setAttribute('name', `post_tag-${index}-name`);
    });

    const postTagTotalFormsInput = document.querySelector('#id_post_tag-TOTAL_FORMS');
    if (postTagTotalFormsInput) {
        postTagTotalFormsInput.value = post_tag_forms.length;
    }
});