const choices = document.querySelectorAll('input[data-min-choices]');

if (choices.length) {
    const firstChoice = choices[0];
    const minChoices = Number(firstChoice.dataset.minChoices);

    function validateChoices() {
        const checked = document.querySelectorAll('input[data-min-choices]:checked');
        firstChoice.setCustomValidity(checked.length < minChoices ? 'Выберите минимум два фильма.' : '');
    }

    choices.forEach(choice => choice.addEventListener('change', validateChoices));
    validateChoices();
}
