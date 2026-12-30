// data-copy="id" のボタンを押すと、その id の文字をそのままコピーする。できない所では、文字を選んだ状態にする
for (const b of document.querySelectorAll('[data-copy]')) {
  const from = document.getElementById(b.dataset.copy), said = b.nextElementSibling; let t;
  b.onclick = async () => {
    let ok = true;
    try { await navigator.clipboard.writeText(from.textContent); } catch { ok = false; getSelection().selectAllChildren(from); }
    b.classList.toggle('ok', ok); b.textContent = ok ? 'コピーしました' : '選びました'; said.textContent = ok ? 'コピーしました' : '文字を選びました。長押しか、コピーのキーでコピーしてください';
    clearTimeout(t); t = setTimeout(() => { b.classList.remove('ok'); b.textContent = 'コピー'; said.textContent = ''; }, 2500);
  };
}
