const shot = document.querySelector('#shot');
const image = document.querySelector('#image');
const themes = document.querySelectorAll('[data-src]');
const dialog = document.querySelector('dialog');
const enlarged = dialog.querySelector('img');

for (const button of themes) {
  button.addEventListener('click', () => {
    for (const theme of themes) theme.setAttribute('aria-pressed', String(theme === button));
    image.href = shot.src = button.dataset.src;
    shot.alt = button.dataset.src === 'inbox.png' ? 'Inbox with threads sorted by urgency and sample provider usage' : button.textContent + ' theme with project threads on the left and sample session and weekly usage on the right';
  });
}

function expand() {
  enlarged.src = shot.src;
  enlarged.alt = shot.alt;
  dialog.showModal();
}
document.querySelector('#expand').addEventListener('click', expand);
image.addEventListener('click', event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  expand();
});
dialog.addEventListener('click', event => {
  if (event.target !== enlarged) dialog.close();
});
document.documentElement.classList.add('interactive');
