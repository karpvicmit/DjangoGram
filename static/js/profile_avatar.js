// Получаем элементы
const avatarPreview = document.getElementById('avatar-preview');
const avatarInput = document.getElementById('avatar-input');

// Обработчик клика по изображению
avatarPreview.addEventListener('click', () => {
    avatarInput.click();
});

// Обработчик выбора файла
avatarInput.addEventListener('change', (event) => {
    const file = event.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            // Обновляем изображение аватара
            avatarPreview.src = e.target.result;
        };
        reader.readAsDataURL(file);
    }
});
