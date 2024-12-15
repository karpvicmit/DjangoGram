document.addEventListener('DOMContentLoaded', () => {
    const new_image = document.getElementById('new-image');
    const photoFields = document.getElementById('photoFields');


    new_image.addEventListener('click', (event) => {
        // const file = event.target.files[0];
        // if (file) {
        //     const reader = new FileReader();
        //     reader.onload = (e) => {
        //         // Обновляем изображение аватара
        //         avatarPreview.src = e.target.result;
        //         const newField = document.createElement('div');
        //         newField.classList.add('carousel-item ', 'input-group', 'mb-3');
        //         newField.innerHTML = `
        //             <img src="e.target.result" class="d-block w-100" alt="photo">
        //             <input type="file" name="images" class="form-control" accept="image/*">
        //             <button type="button" class="btn btn-danger remove-photo">Delete</button>
        //         `;
        //         photoFields.prepend(newField);
        //     };
        //     reader.readAsDataURL(file);
        // }

        const newField = document.createElement('div');
        newField.classList.add('carousel-item ', 'input-group', 'mb-3');
        newField.innerHTML = `
<!--            <img src="e.target.result" class="d-block w-100" alt="photo">-->
            <input type="file" name="images" class="form-control" accept="image/*">
            <button type="button" class="btn btn-danger remove-photo">Delete</button>
        `;
        photoFields.prepend(newField);

    });

    photoFields.addEventListener('click', (event) => {
        if (event.target.classList.contains('remove-photo')) {
            const fieldToRemove = event.target.closest('.input-group');
            photoFields.removeChild(fieldToRemove);
        }
    });
});
