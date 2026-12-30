// data-copy="id" のボタンを押すと、その id の文字をそのままコピーする。できない所では、文字を選んだ状態にして、そう書く
for (const b of document.querySelectorAll('[data-copy]')) {
  const from = document.getElementById(b.dataset.copy), said = b.nextElementSibling, name = b.getAttribute('aria-label'); let t;
  const show = (state, label, text) => { b.dataset.state = state; b.setAttribute('aria-label', label); said.textContent = text; };
  b.onclick = async () => {
    try { await navigator.clipboard.writeText(from.textContent); show('ok', 'コピーしました', 'コピーしました'); }
    catch { getSelection().selectAllChildren(from); show('ng', name, 'コピーできなかったので、文字を選びました。長押しか、コピーのキーでコピーしてください'); }
    clearTimeout(t); t = setTimeout(show, b.dataset.state === 'ok' ? 2500 : 8000, '', name, '');
  };
}
