// data-copy="id" のボタンを押すと、その id の文字をコピーする。できない所では、文字を選んだ状態にする
for (const b of document.querySelectorAll('[data-copy]')) b.onclick = async () => {
  const from = document.getElementById(b.dataset.copy), said = b.nextElementSibling;
  try { await navigator.clipboard.writeText(from.textContent); said.textContent = 'コピーしました'; }
  catch { getSelection().selectAllChildren(from); said.textContent = '上の文字を選びました。コピーして使ってください'; }
};
