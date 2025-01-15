
const imageFields = document.getElementById('image-fields');

document.getElementById('add-image').addEventListener('click', function() {
    const newField = document.createElement('div');
    newField.classList.add('card', 'col-md-3');
    newField.innerHTML = `
        <img id="image-preview"
             src=${staticImagePath}
             alt="image"
             class="card-img-top">
        <input id="image-input"
               type="file"
               name="images"
               class="form-control"
               accept="image/*"
               hidden>
        <button id="delete-btn"
                type="button" 
                class="btn btn-danger delete-image">
            Delete
        </button>
    `;
    imageFields.appendChild(newField);
});

document.getElementById('image-fields').addEventListener('click', function(event) {
    if (event.target.id === 'delete-btn') {
        event.target.parentElement.remove();
    }
    else if (event.target.id === 'image-preview'){
        const card = event.target.closest('.card');

        const fileInput = card.querySelector('input[type="file"]');

        if (fileInput) {
            fileInput.click();
        }
    }
});

document.getElementById('image-fields').addEventListener('change', function(event) {
    if (event.target.id === 'mage-input') {
        const card = event.target.closest('.card');
        const image = card.querySelector('#image-preview');
        const file = event.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = (e) => {
                image.src = e.target.result;
            };
            reader.readAsDataURL(file);
        }
    }
});
// Tags

const tagsContainer = document.getElementById('tags-container');
const addTagBtn = document.getElementById('add-tag-btn');
const totalForms = document.querySelector('#id_post_tags-TOTAL_FORMS');

addTagBtn.addEventListener('click', function () {
    let currentFormCount = parseInt(totalForms.value);
    let newForm = `
        <div class="input-group mb-2">
            <input type="text" name="post_tag-${currentFormCount}-name" class="form-control" aria-label="post_tag">
            <button type="button" class="btn btn-danger delete-tag">Delete</button>
        </div>
    `;
    tagsContainer.insertAdjacentHTML('beforeend', newForm);
    totalForms.value = currentFormCount + 1;
});

tagsContainer.addEventListener('click', function (e) {
    if (e.target.classList.contains('delete-tag')) {
        e.target.closest('.input-group').remove();
        let forms = document.querySelectorAll('.input-group');
        totalForms.value = forms.length;
        updatePostTagsFormIndexes();
    }
});

function updatePostTagsFormIndexes() {
    const post_tags_forms = tagsContainer.querySelectorAll('input[aria-label="post_tag"]');
    post_tags_forms.forEach((input, index) => {
        input.name = `post_tag-${index}-name`;
    });
}
