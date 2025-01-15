
// POST IMAGES

const imageFields = document.getElementById('image-fields');
const addImageBtn = document.getElementById('add-image-btn');
const postImageTotalFormsInput = document.querySelector('#id_post_image-TOTAL_FORMS');
let postImageFormIndex = postImageTotalFormsInput.value;

function updatePostImageTotalFormsInput() {
    const post_image_forms = tagsContainer.querySelectorAll('input[aria-label="post_image"]');
    const postImageTotalFormsInput = document.querySelector('#id_post_image-TOTAL_FORMS');
    postImageTotalFormsInput.value = post_image_forms.length
}

addImageBtn.addEventListener('click', function() {
    fetch("posts/image/create/")
            .then(response => response.text())
            .then(html => {
                const newPostImageForm = html.replace(/__prefix__/g, postImageFormIndex.toString());
                imageFields.insertAdjacentHTML("beforeend", newPostImageForm);
                postImageFormIndex += 1;
            })
            .catch(error => {
                console.error("Error loading empty form:", error);
            });
    updatePostImageTotalFormsInput();
});



imageFields.addEventListener('click', function(event) {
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

imageFields.addEventListener('change', function(event) {
    if (event.target.name === 'image_url') {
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


// POST TAGS

// const tagsContainer = document.getElementById('tags-container');
// const addTagBtn = document.getElementById('add-tag-btn');
// const postTagTotalFormsInput = document.querySelector('#id_post_tag-TOTAL_FORMS');
// let postTagFormIndex = postTagTotalFormsInput.value;
//
// addTagBtn.addEventListener('click', function () {
//     fetch("posts/tag/create/")
//             .then(response => response.text())
//             .then(html => {
//                 const newPostImageForm = html.replace(/__prefix__/g, postImageFormIndex.toString());
//                 imageFields.insertAdjacentHTML("beforeend", newPostImageForm);
//                 postImageFormIndex += 1;
//             })
//             .catch(error => {
//                 console.error("Error loading empty form:", error);
//             });
//     updatePostImageTotalFormsInput();
// });
//
// tagsContainer.addEventListener('click', function (e) {
//     if (e.target.classList.contains('delete-tag')) {
//         e.target.closest('.input-group').remove();
//         let forms = document.querySelectorAll('.input-group');
//         totalForms.value = forms.length;
//         updatePostTagsFormIndexes();
//     }
// });
//
// function updatePostTagTotalFormsInput() {
//     const post_tag_forms = tagsContainer.querySelectorAll('input[aria-label="post_tag"]');
//     postTagTotalFormsInput.value = post_tag_forms.length
// }
